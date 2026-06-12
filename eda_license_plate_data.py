#!/usr/bin/env python3
"""EDA for the MultiFrame-LPR training data."""

from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw


EXPECTED_CHARS = set("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}


def safe_plate_text(annotation_path: Path) -> tuple[str, str]:
    try:
        data = json.loads(annotation_path.read_text())
        if isinstance(data, list):
            data = data[0] if data else {}
        text = data.get("plate_text", data.get("license_plate", data.get("text", "")))
        return str(text).strip().upper(), ""
    except Exception as exc:  # pragma: no cover - diagnostic script
        return "", str(exc)


def image_basic_stats(path: Path) -> dict:
    with Image.open(path) as img:
        width, height = img.size
        mode = img.mode
        arr = np.asarray(img.convert("L"), dtype=np.float32)

    # Fast, dependency-free sharpness proxy from squared image gradients.
    dx = np.diff(arr, axis=1)
    dy = np.diff(arr, axis=0)
    sharpness = float((dx * dx).mean() + (dy * dy).mean())
    return {
        "width": width,
        "height": height,
        "mode": mode,
        "mean_luma": float(arr.mean()),
        "std_luma": float(arr.std()),
        "min_luma": int(arr.min()),
        "max_luma": int(arr.max()),
        "sharpness": sharpness,
        "file_size": path.stat().st_size,
    }


def quantiles(values: list[float]) -> dict[str, float]:
    if not values:
        return {}
    series = pd.Series(values)
    return {
        "min": float(series.min()),
        "p05": float(series.quantile(0.05)),
        "p25": float(series.quantile(0.25)),
        "median": float(series.quantile(0.50)),
        "p75": float(series.quantile(0.75)),
        "p95": float(series.quantile(0.95)),
        "max": float(series.max()),
        "mean": float(series.mean()),
    }


def markdown_table(df: pd.DataFrame | pd.Series, include_index: bool = True) -> str:
    if isinstance(df, pd.Series):
        df = df.to_frame()
    if include_index:
        df = df.reset_index()
    headers = [str(col) for col in df.columns]
    rows = [[str(value) for value in row] for row in df.to_numpy().tolist()]
    widths = [
        max(len(headers[idx]), *(len(row[idx]) for row in rows)) if rows else len(headers[idx])
        for idx in range(len(headers))
    ]

    def render_row(values: list[str]) -> str:
        return "| " + " | ".join(value.ljust(widths[idx]) for idx, value in enumerate(values)) + " |"

    separator = "| " + " | ".join("-" * width for width in widths) + " |"
    return "\n".join([render_row(headers), separator, *(render_row(row) for row in rows)])


def plot_outputs(tracks_df: pd.DataFrame, images_df: pd.DataFrame, out_dir: Path) -> None:
    import matplotlib.pyplot as plt

    plt.style.use("default")

    def save_bar(series: pd.Series, title: str, filename: str, xlabel: str = "") -> None:
        fig, ax = plt.subplots(figsize=(10, 5))
        series.plot(kind="bar", ax=ax, color="#3E7CB1")
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Count")
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()
        fig.savefig(out_dir / filename, dpi=160)
        plt.close(fig)

    save_bar(tracks_df["scenario"].value_counts().sort_index(), "Tracks by scenario", "tracks_by_scenario.png")
    save_bar(tracks_df["plate_type"].value_counts().sort_index(), "Tracks by plate type", "tracks_by_plate_type.png")
    save_bar(tracks_df["label_len"].value_counts().sort_index(), "Plate text length", "label_length_distribution.png")
    save_bar(tracks_df["lr_count"].value_counts().sort_index(), "LR frame count per track", "lr_frame_count.png")
    save_bar(tracks_df["hr_count"].value_counts().sort_index(), "HR frame count per track", "hr_frame_count.png")

    char_counts = Counter("".join(tracks_df["label"].dropna().tolist()))
    char_series = pd.Series(dict(sorted(char_counts.items())))
    save_bar(char_series, "Character frequency in labels", "char_frequency.png", "Character")

    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, image_kind in zip(axes[0], ["lr", "hr"]):
        subset = images_df[images_df["image_kind"] == image_kind]
        ax.hist(subset["mean_luma"], bins=50, color="#638B66", alpha=0.85)
        ax.set_title(f"{image_kind.upper()} mean brightness")
        ax.set_xlabel("Mean luma")
        ax.set_ylabel("Images")
        ax.grid(axis="y", alpha=0.25)
    for ax, image_kind in zip(axes[1], ["lr", "hr"]):
        subset = images_df[images_df["image_kind"] == image_kind]
        ax.hist(subset["sharpness"], bins=50, color="#B65F49", alpha=0.85)
        ax.set_title(f"{image_kind.upper()} sharpness proxy")
        ax.set_xlabel("Gradient energy")
        ax.set_ylabel("Images")
        ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_dir / "image_quality_histograms.png", dpi=160)
    plt.close(fig)


def create_montage(tracks_df: pd.DataFrame, out_dir: Path, seed: int, per_group: int = 5) -> None:
    rng = random.Random(seed)
    selected = []
    for (_, _), group in tracks_df.groupby(["scenario", "plate_type"]):
        rows = group.to_dict("records")
        selected.extend(rng.sample(rows, min(per_group, len(rows))))

    thumb_w, thumb_h = 160, 64
    pad = 12
    label_h = 34
    cols = 5
    rows = math.ceil(len(selected) / cols)
    canvas = Image.new("RGB", (cols * (thumb_w + pad) + pad, rows * (thumb_h + label_h + pad) + pad), "white")
    draw = ImageDraw.Draw(canvas)

    for idx, item in enumerate(selected):
        lr_paths = sorted(Path(item["track_path"]).glob("lr-*"))
        if not lr_paths:
            continue
        with Image.open(lr_paths[len(lr_paths) // 2]) as img:
            img = img.convert("RGB")
            img.thumbnail((thumb_w, thumb_h), Image.Resampling.BICUBIC)
            tile = Image.new("RGB", (thumb_w, thumb_h), (245, 245, 245))
            tile.paste(img, ((thumb_w - img.width) // 2, (thumb_h - img.height) // 2))

        x = pad + (idx % cols) * (thumb_w + pad)
        y = pad + (idx // cols) * (thumb_h + label_h + pad)
        canvas.paste(tile, (x, y))
        caption = f"{item['scenario']} {item['plate_type']} | {item['label']}"
        draw.text((x, y + thumb_h + 4), caption[:30], fill=(30, 30, 30))

    canvas.save(out_dir / "sample_lr_montage.png")


def scan_dataset(data_root: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    track_dirs = sorted(path for path in data_root.rglob("track_*") if path.is_dir())
    tracks = []
    images = []
    errors = []

    for idx, track_path in enumerate(track_dirs, start=1):
        rel_parts = track_path.relative_to(data_root).parts
        scenario = rel_parts[0] if len(rel_parts) >= 1 else "unknown"
        plate_type = rel_parts[1] if len(rel_parts) >= 2 else "unknown"
        annotation_path = track_path / "annotations.json"
        label, annotation_error = safe_plate_text(annotation_path) if annotation_path.exists() else ("", "missing")
        lr_files = sorted(p for p in track_path.glob("lr-*") if p.suffix.lower() in IMAGE_SUFFIXES)
        hr_files = sorted(p for p in track_path.glob("hr-*") if p.suffix.lower() in IMAGE_SUFFIXES)

        invalid_chars = "".join(sorted(set(label) - EXPECTED_CHARS))
        row = {
            "track_id": track_path.name,
            "track_path": str(track_path),
            "scenario": scenario,
            "plate_type": plate_type,
            "label": label,
            "label_len": len(label),
            "unique_chars": "".join(sorted(set(label))),
            "invalid_chars": invalid_chars,
            "annotation_error": annotation_error,
            "lr_count": len(lr_files),
            "hr_count": len(hr_files),
            "total_images": len(lr_files) + len(hr_files),
        }
        tracks.append(row)

        for image_kind, file_list in (("lr", lr_files), ("hr", hr_files)):
            for frame_idx, image_path in enumerate(file_list, start=1):
                try:
                    stats = image_basic_stats(image_path)
                    images.append(
                        {
                            "track_id": track_path.name,
                            "scenario": scenario,
                            "plate_type": plate_type,
                            "label": label,
                            "image_kind": image_kind,
                            "frame_index": frame_idx,
                            "path": str(image_path),
                            **stats,
                        }
                    )
                except Exception as exc:  # pragma: no cover - diagnostic script
                    errors.append({"path": str(image_path), "error": str(exc)})

        if idx % 1000 == 0:
            print(f"Scanned {idx:,}/{len(track_dirs):,} tracks...")

    meta = {"image_errors": errors}
    return pd.DataFrame(tracks), pd.DataFrame(images), meta


def write_report(tracks_df: pd.DataFrame, images_df: pd.DataFrame, meta: dict, out_dir: Path, data_root: Path) -> None:
    lines = []
    lines.append("# MultiFrame-LPR Train Data EDA")
    lines.append("")
    lines.append(f"- Data root: `{data_root}`")
    lines.append(f"- Tracks: {len(tracks_df):,}")
    lines.append(f"- Images: {len(images_df):,}")
    lines.append(f"- LR images: {(images_df['image_kind'] == 'lr').sum():,}")
    lines.append(f"- HR images: {(images_df['image_kind'] == 'hr').sum():,}")
    lines.append(f"- Unique plate labels: {tracks_df['label'].nunique():,}")
    lines.append("")

    complete_5_lr = int((tracks_df["lr_count"] == 5).sum())
    complete_5_hr = int((tracks_df["hr_count"] == 5).sum())
    lines.append("## Data Integrity")
    lines.append("")
    lines.append(f"- Tracks with exactly 5 LR frames: {complete_5_lr:,} ({complete_5_lr / len(tracks_df):.2%})")
    lines.append(f"- Tracks with exactly 5 HR frames: {complete_5_hr:,} ({complete_5_hr / len(tracks_df):.2%})")
    lines.append(f"- Missing/invalid annotations: {(tracks_df['annotation_error'] != '').sum():,}")
    lines.append(f"- Empty labels: {(tracks_df['label_len'] == 0).sum():,}")
    lines.append(f"- Labels with chars outside 0-9/A-Z: {(tracks_df['invalid_chars'] != '').sum():,}")
    lines.append(f"- Image read errors: {len(meta['image_errors']):,}")
    lines.append("")

    lines.append("## Scenario And Plate Type")
    lines.append("")
    lines.append(markdown_table(tracks_df.groupby(["scenario", "plate_type"]).size().rename("tracks")))
    lines.append("")

    label_lengths = tracks_df["label_len"].tolist()
    lines.append("## Plate Text")
    lines.append("")
    lines.append(f"- Label length range: {min(label_lengths)} to {max(label_lengths)}")
    lines.append(f"- Label length mean/median: {mean(label_lengths):.2f} / {median(label_lengths):.2f}")
    duplicate_labels = tracks_df["label"].value_counts()
    repeated = duplicate_labels[duplicate_labels > 1]
    lines.append(f"- Labels appearing in multiple tracks: {len(repeated):,}")
    if len(repeated) > 0:
        lines.append("")
        lines.append("Top repeated labels:")
        lines.append(markdown_table(repeated.head(20).rename("tracks")))
    lines.append("")

    char_counts = Counter("".join(tracks_df["label"].tolist()))
    char_table = pd.DataFrame(
        [{"char": char, "count": count, "share": count / sum(char_counts.values())} for char, count in sorted(char_counts.items())]
    )
    lines.append("Character counts:")
    lines.append(markdown_table(char_table, include_index=False))
    lines.append("")

    lines.append("## Image Properties")
    lines.append("")
    dims = images_df.groupby(["image_kind", "width", "height"]).size().rename("images").reset_index()
    top_dims = (
        dims.sort_values(["image_kind", "images"], ascending=[True, False])
        .groupby("image_kind", group_keys=False)
        .head(15)
    )
    lines.append("Image dimensions:")
    lines.append(markdown_table(top_dims, include_index=False))
    lines.append("")

    for image_kind in ["lr", "hr"]:
        subset = images_df[images_df["image_kind"] == image_kind]
        lines.append(f"### {image_kind.upper()} Quality")
        lines.append("")
        for column in ["mean_luma", "std_luma", "sharpness", "file_size"]:
            q = quantiles(subset[column].tolist())
            lines.append(
                f"- `{column}`: min {q['min']:.2f}, p05 {q['p05']:.2f}, median {q['median']:.2f}, "
                f"p95 {q['p95']:.2f}, max {q['max']:.2f}, mean {q['mean']:.2f}"
            )
        lines.append("")

    lines.append("## Generated Files")
    lines.append("")
    for name in [
        "tracks.csv",
        "images.csv",
        "tracks_by_scenario.png",
        "tracks_by_plate_type.png",
        "label_length_distribution.png",
        "char_frequency.png",
        "image_quality_histograms.png",
        "sample_lr_montage.png",
    ]:
        lines.append(f"- `{name}`")
    lines.append("")

    (out_dir / "eda_report.md").write_text("\n".join(lines))
    if meta["image_errors"]:
        pd.DataFrame(meta["image_errors"]).to_csv(out_dir / "image_errors.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="EDA for MultiFrame-LPR train data")
    parser.add_argument("--data-root", default="data/train", type=Path)
    parser.add_argument("--out-dir", default="reports/eda_train", type=Path)
    parser.add_argument("--seed", default=42, type=int)
    parser.add_argument("--reuse-existing", action="store_true", help="Reuse tracks.csv and images.csv if available")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    tracks_csv = args.out_dir / "tracks.csv"
    images_csv = args.out_dir / "images.csv"
    if args.reuse_existing and tracks_csv.exists() and images_csv.exists():
        tracks_df = pd.read_csv(tracks_csv, keep_default_na=False)
        images_df = pd.read_csv(images_csv)
        meta = {"image_errors": []}
    else:
        tracks_df, images_df, meta = scan_dataset(args.data_root)
        tracks_df.to_csv(tracks_csv, index=False)
        images_df.to_csv(images_csv, index=False)
    with (args.out_dir / "eda_summary.json").open("w") as f:
        json.dump(
            {
                "tracks": int(len(tracks_df)),
                "images": int(len(images_df)),
                "image_errors": len(meta["image_errors"]),
                "scenarios": tracks_df["scenario"].value_counts().to_dict(),
                "plate_types": tracks_df["plate_type"].value_counts().to_dict(),
            },
            f,
            indent=2,
        )

    plot_outputs(tracks_df, images_df, args.out_dir)
    create_montage(tracks_df, args.out_dir, args.seed)
    write_report(tracks_df, images_df, meta, args.out_dir, args.data_root)
    print(f"EDA complete: {args.out_dir / 'eda_report.md'}")


if __name__ == "__main__":
    main()
