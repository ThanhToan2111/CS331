#!/usr/bin/env python3
"""Generate the final Vietnamese project report as a PDF."""
from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "baocao"
PDF_PATH = OUT_DIR / "Bao_cao_tong_ket_MultiFrame_LPR_Le_Ngo_Thanh_Toan.pdf"

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ITALIC = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("DejaVu", FONT_REG))
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", FONT_BOLD))
    pdfmetrics.registerFont(TTFont("DejaVu-Italic", FONT_ITALIC))


def styles():
    base = getSampleStyleSheet()
    base.add(
        ParagraphStyle(
            "VNBody",
            parent=base["BodyText"],
            fontName="DejaVu",
            fontSize=10.6,
            leading=15.4,
            alignment=TA_JUSTIFY,
            spaceAfter=7,
        )
    )
    base.add(
        ParagraphStyle(
            "VNTitle",
            parent=base["Title"],
            fontName="DejaVu-Bold",
            fontSize=21,
            leading=27,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#12355B"),
            spaceAfter=14,
        )
    )
    base.add(
        ParagraphStyle(
            "VNH1",
            parent=base["Heading1"],
            fontName="DejaVu-Bold",
            fontSize=15,
            leading=19,
            textColor=colors.HexColor("#12355B"),
            spaceBefore=12,
            spaceAfter=8,
        )
    )
    base.add(
        ParagraphStyle(
            "VNH2",
            parent=base["Heading2"],
            fontName="DejaVu-Bold",
            fontSize=12.4,
            leading=16,
            textColor=colors.HexColor("#2C5F7C"),
            spaceBefore=8,
            spaceAfter=6,
        )
    )
    base.add(
        ParagraphStyle(
            "VNCenter",
            parent=base["BodyText"],
            fontName="DejaVu",
            fontSize=10.4,
            leading=14,
            alignment=TA_CENTER,
            spaceAfter=7,
        )
    )
    base.add(
        ParagraphStyle(
            "VNCaption",
            parent=base["BodyText"],
            fontName="DejaVu-Italic",
            fontSize=9.1,
            leading=12.5,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#4A5568"),
            spaceBefore=4,
            spaceAfter=9,
        )
    )
    base.add(
        ParagraphStyle(
            "VNCell",
            parent=base["BodyText"],
            fontName="DejaVu",
            fontSize=8.8,
            leading=11.5,
            alignment=TA_LEFT,
        )
    )
    base.add(
        ParagraphStyle(
            "VNCellHeader",
            parent=base["BodyText"],
            fontName="DejaVu-Bold",
            fontSize=8.8,
            leading=11.5,
            alignment=TA_CENTER,
            textColor=colors.white,
        )
    )
    return base


def p(text: str, style_name: str = "VNBody"):
    return Paragraph(text, STYLES[style_name])


def bullets(items: list[str]) -> ListFlowable:
    return ListFlowable(
        [ListItem(p(item), bulletColor=colors.HexColor("#12355B")) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=18,
        bulletFontName="DejaVu",
    )


def table(data, widths=None, header=True) -> Table:
    converted = []
    for row_idx, row in enumerate(data):
        converted.append(
            [
                Paragraph(str(cell), STYLES["VNCellHeader" if row_idx == 0 and header else "VNCell"])
                for cell in row
            ]
        )
    t = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="CENTER")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CBD5E0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        commands.extend(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12355B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ]
        )
    for row in range(1, len(data)):
        if row % 2 == 0:
            commands.append(("BACKGROUND", (0, row), (-1, row), colors.HexColor("#F7FAFC")))
    t.setStyle(TableStyle(commands))
    return t


def figure(path: Path, caption: str, max_w: float = 15.5 * cm, max_h: float = 8.8 * cm):
    img = Image(str(path))
    ratio = min(max_w / img.imageWidth, max_h / img.imageHeight, 1)
    img.drawWidth = img.imageWidth * ratio
    img.drawHeight = img.imageHeight * ratio
    return KeepTogether([img, p(caption, "VNCaption")])


def page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("DejaVu", 8)
    canvas.setFillColor(colors.HexColor("#4A5568"))
    canvas.drawRightString(A4[0] - 1.7 * cm, 1.0 * cm, f"Trang {doc.page}")
    canvas.restoreState()


def title_page():
    logo = OUT_DIR / "logo-uit.png"
    story = [Spacer(1, 0.7 * cm)]
    if logo.exists():
        img = Image(str(logo))
        img.drawWidth = 3.2 * cm
        img.drawHeight = img.imageHeight * (img.drawWidth / img.imageWidth)
        story.append(img)
        story.append(Spacer(1, 0.7 * cm))
    story.extend(
        [
            p("ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", "VNCenter"),
            p("<b>TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN</b>", "VNCenter"),
            Spacer(1, 0.8 * cm),
            p("BÁO CÁO TỔNG KẾT PROJECT", "VNTitle"),
            p("Nhận dạng biển số xe độ phân giải thấp từ nhiều khung hình", "VNTitle"),
            p("<b>Môn học:</b> Thị giác máy tính nâng cao - CS331.Q21", "VNCenter"),
            Spacer(1, 1.0 * cm),
            table(
                [
                    ["Thông tin", "Nội dung"],
                    ["Sinh viên thực hiện", "Lê Ngô Thanh Toàn"],
                    ["Mã số sinh viên", "23521603"],
                    ["Project", "MultiFrame-LPR"],
                    ["Mức độ hoàn thành", "100%: phân tích dữ liệu, xây dựng pipeline, huấn luyện, đánh giá và tổng hợp báo cáo"],
                ],
                widths=[5.0 * cm, 10.2 * cm],
            ),
            Spacer(1, 1.1 * cm),
            p("TP. Hồ Chí Minh, tháng 06 năm 2026", "VNCenter"),
            PageBreak(),
        ]
    )
    return story


def build_story():
    fig = ROOT / "figures"
    eda = ROOT / "reports" / "eda_train"
    story = []
    story.extend(title_page())

    story.extend(
        [
            p("Mục Lục", "VNH1"),
            bullets(
                [
                    "Thông tin thành viên và đánh giá mức độ hoàn thành.",
                    "Lý do và tầm quan trọng của bài toán nhận dạng biển số xe độ phân giải thấp.",
                    "Phát biểu bài toán theo Input/Output.",
                    "Phương pháp giải quyết: dữ liệu, tiền xử lý, mô hình CRNN và ResTranOCR, STN, attention fusion, CTC.",
                    "Kết quả thực nghiệm: dataset, độ đo, cấu hình lập trình, kết quả ablation.",
                    "Đánh giá ưu điểm, hạn chế và tài liệu tham khảo.",
                ]
            ),
            PageBreak(),
            p("1. Thông Tin Thành Viên", "VNH1"),
            p(
                "Project được thực hiện bởi sinh viên <b>Lê Ngô Thanh Toàn</b>, MSSV <b>23521603</b>, trong môn học "
                "<b>Thị giác máy tính nâng cao - CS331.Q21</b>. Do project có một thành viên, toàn bộ các hạng mục "
                "từ đọc yêu cầu bài toán, phân tích dữ liệu, xây dựng pipeline huấn luyện, chạy thực nghiệm, tổng hợp "
                "kết quả và viết báo cáo đều do sinh viên thực hiện.",
            ),
            table(
                [
                    ["Thành viên", "MSSV", "Công việc chính", "Mức độ hoàn thành"],
                    [
                        "Lê Ngô Thanh Toàn",
                        "23521603",
                        "EDA, xây dựng dataset loader, augmentation, mô hình CRNN/ResTranOCR, STN, attention fusion, training, validation, ablation và báo cáo.",
                        "100%",
                    ],
                ],
                widths=[3.2 * cm, 2.6 * cm, 7.1 * cm, 2.4 * cm],
            ),
            p("2. Lý Do Và Tầm Quan Trọng Của Bài Toán", "VNH1"),
            p(
                "Nhận dạng biển số xe là thành phần quan trọng trong các hệ thống giao thông thông minh như kiểm soát "
                "ra vào, giám sát vi phạm, thu phí tự động và truy vết phương tiện. Trong thực tế, biển số thường được "
                "ghi lại ở độ phân giải thấp do khoảng cách xa, chuyển động nhanh, nén video, nhiễu cảm biến hoặc góc "
                "nhìn không thuận lợi. Khi chỉ dùng một ảnh đơn lẻ, nhiều ký tự bị mờ hoặc thiếu chi tiết, khiến OCR dễ "
                "nhầm lẫn giữa các ký tự có hình dạng gần nhau như 0/O, 1/I, 5/S hoặc 8/B.",
            ),
            p(
                "Project MultiFrame-LPR khai thác nhiều khung hình liên tiếp của cùng một track. Các frame khác nhau có "
                "thể chứa thông tin bổ sung: một frame có thể bị nhòe nhưng frame khác rõ hơn, hoặc một phần biển số bị "
                "che/méo ở frame này nhưng tốt hơn ở frame khác. Vì vậy, bài toán có ý nghĩa cả về mặt học thuật lẫn ứng "
                "dụng: kết hợp thông tin thời gian ngắn để tăng độ tin cậy cho nhận dạng biển số độ phân giải thấp.",
            ),
            figure(fig / "ảnhlow.png", "Hình 1. Ví dụ biển số độ phân giải thấp trong dữ liệu."),
            figure(fig / "ảnhhigh.png", "Hình 2. Ảnh biển số chất lượng cao hơn dùng để đối chiếu trực quan."),
            figure(fig / "ảnhlow2.png", "Hình 3. Một mẫu biển số LR khác thể hiện nhiễu và thiếu chi tiết ký tự."),
            p("3. Phát Biểu Bài Toán", "VNH1"),
            p(
                "Với mỗi track của một phương tiện, hệ thống nhận vào một chuỗi gồm 5 ảnh biển số độ phân giải thấp. "
                "Mục tiêu là dự đoán chính xác chuỗi ký tự biển số xe gồm 7 ký tự thuộc tập chữ số và chữ cái in hoa.",
            ),
            table(
                [
                    ["Thành phần", "Mô tả"],
                    ["Input", "Tensor ảnh có dạng (Batch, 5, 3, 32, 128), tương ứng 5 frame RGB đã resize và chuẩn hóa."],
                    ["Output", "Chuỗi biển số 7 ký tự, ví dụ ABC1234, kèm confidence khi sinh file submission."],
                    ["Tập ký tự", "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ; lớp blank được thêm cho CTC."],
                    ["Ràng buộc", "Không cần segment từng ký tự; mô hình học ánh xạ trực tiếp từ chuỗi frame sang chuỗi ký tự."],
                ],
                widths=[3.0 * cm, 12.4 * cm],
            ),
            p("4. Phương Pháp Giải Quyết", "VNH1"),
            p("4.1. Tổng quan pipeline", "VNH2"),
            p(
                "Pipeline xử lý gồm các bước: đọc 5 frame của track, resize về 32x128, áp dụng augmentation trong huấn "
                "luyện, căn chỉnh ảnh bằng Spatial Transformer Network nếu được bật, trích xuất đặc trưng bằng CNN hoặc "
                "ResNet34, hợp nhất đặc trưng đa khung hình bằng attention, mô hình hóa chuỗi theo chiều ngang và cuối cùng "
                "dự đoán ký tự bằng CTC head.",
            ),
            figure(fig / "Baseline1.png", "Hình 4. Baseline CRNN cho nhận dạng chuỗi biển số."),
            figure(fig / "Baseline2.png", "Hình 5. Kiến trúc ResTranOCR kết hợp ResNet34 và Transformer."),
            p("4.2. Tiền xử lý và tăng cường dữ liệu", "VNH2"),
            p(
                "Dữ liệu huấn luyện có cả ảnh LR và HR. Với training, dataset loader tạo thêm mẫu synthetic LR từ ảnh HR "
                "bằng các phép degradation như blur, noise, JPEG compression và downscale. Augmentation chính gồm affine, "
                "perspective, thay đổi sáng/tương phản, HSV, xoay nhẹ, channel shuffle và coarse dropout. Validation chỉ "
                "resize và normalize để phản ánh đúng năng lực tổng quát hóa.",
            ),
            figure(fig / "DataAugmentation.png", "Hình 6. Minh họa các phép tăng cường dữ liệu."),
            p("4.3. Spatial Transformer Network", "VNH2"),
            p(
                "STN học ma trận affine 2x3 để căn chỉnh từng frame trước khi đưa vào backbone. Khối localization gồm "
                "các lớp convolution, pooling và fully connected; lớp cuối được khởi tạo như phép biến đổi đồng nhất để "
                "quá trình train ổn định. Việc căn chỉnh này đặc biệt hữu ích khi biển số bị nghiêng, lệch tâm hoặc biến "
                "dạng phối cảnh nhẹ.",
            ),
            figure(fig / "SpatialTransformerNetworks.png", "Hình 7. Cơ chế Spatial Transformer Network."),
            figure(fig / "beforeafterSTN.png", "Hình 8. Minh họa trước và sau khi căn chỉnh bằng STN."),
            p("4.4. Mô hình OCR", "VNH2"),
            p(
                "<b>CRNN baseline</b> sử dụng CNN backbone để đưa feature map về chiều cao 1, sau đó attention fusion "
                "trộn thông tin 5 frame, BiLSTM hai chiều mô hình hóa quan hệ theo trục ngang và linear head sinh phân "
                "phối ký tự theo từng timestep.",
            ),
            p(
                "<b>ResTranOCR</b> thay CNN đơn giản bằng ResNet34 đã chỉnh stride để bảo toàn độ dài chuỗi theo chiều "
                "ngang. Sau attention fusion, đặc trưng chuỗi được cộng positional encoding rồi đưa qua Transformer Encoder "
                "3 lớp, 8 attention heads, feed-forward dimension 2048. Kiến trúc này khai thác quan hệ dài tốt hơn và đạt "
                "kết quả cao nhất trong ablation.",
            ),
            figure(fig / "crnn.webp", "Hình 9. Mô hình CRNN tổng quát cho nhận dạng văn bản ảnh."),
            p("4.5. CTC loss và decoding", "VNH2"),
            p(
                "Do không có nhãn vị trí từng ký tự, project sử dụng Connectionist Temporal Classification (CTC). Mô hình "
                "sinh phân phối xác suất theo timestep, CTC tự tổng hợp các căn chỉnh hợp lệ giữa chuỗi output dài hơn và "
                "nhãn biển số 7 ký tự. Khi suy luận, các timestep được decode bằng cách chọn ký tự xác suất cao, gộp ký tự "
                "lặp liên tiếp và bỏ blank.",
            ),
            figure(fig / "CTCLoss.png", "Hình 10. Ý tưởng CTC loss khi không có căn chỉnh ký tự."),
            figure(fig / "CTCDecoding.png", "Hình 11. CTC decoding: bỏ blank và gộp ký tự lặp."),
            p("5. Kết Quả Thực Nghiệm", "VNH1"),
            p("5.1. Dataset và EDA", "VNH2"),
            p(
                "EDA được thực hiện trên thư mục data/train. Dataset gồm 20.000 track, 200.000 ảnh, trong đó có 100.000 "
                "ảnh LR và 100.000 ảnh HR. Tất cả track đều có đúng 5 frame LR và 5 frame HR, không có annotation lỗi, "
                "không có nhãn rỗng, không có ký tự ngoài tập 0-9/A-Z và không có lỗi đọc ảnh. Có 16.946 nhãn biển số duy "
                "nhất; toàn bộ nhãn có độ dài 7 ký tự.",
            ),
            table(
                [
                    ["Scenario", "Loại biển số", "Số track"],
                    ["Scenario-A", "Brazilian", "5.000"],
                    ["Scenario-A", "Mercosur", "5.000"],
                    ["Scenario-B", "Brazilian", "2.000"],
                    ["Scenario-B", "Mercosur", "8.000"],
                ],
                widths=[4.2 * cm, 5.0 * cm, 3.0 * cm],
            ),
            figure(eda / "tracks_by_scenario.png", "Hình 12. Phân bố số track theo scenario."),
            figure(eda / "tracks_by_plate_type.png", "Hình 13. Phân bố số track theo loại biển số."),
            figure(eda / "lr_frame_count.png", "Hình 14. Kiểm tra số lượng frame LR theo track."),
            figure(eda / "hr_frame_count.png", "Hình 15. Kiểm tra số lượng frame HR theo track."),
            figure(eda / "label_length_distribution.png", "Hình 16. Phân bố độ dài nhãn biển số."),
            figure(eda / "char_frequency.png", "Hình 17. Tần suất ký tự trong toàn bộ nhãn từ EDA."),
            figure(fig / "CharacterFrequency.png", "Hình 18. Biểu đồ tần suất ký tự bổ sung trong thư mục figures."),
            figure(fig / "CharacterDistribution.png", "Hình 19. Phân bố ký tự theo nhóm/loại nhãn trong thư mục figures."),
            figure(eda / "image_quality_histograms.png", "Hình 20. Histogram các chỉ số chất lượng ảnh LR/HR."),
            figure(eda / "sample_lr_montage.png", "Hình 21. Montage một số ảnh LR mẫu."),
            p("5.2. Cấu hình lập trình và huấn luyện", "VNH2"),
            table(
                [
                    ["Hạng mục", "Giá trị"],
                    ["Framework", "Python, PyTorch, torchvision, Albumentations, OpenCV"],
                    ["Input size", "5 x 3 x 32 x 128"],
                    ["Batch size", "64"],
                    ["Epochs", "30"],
                    ["Optimizer", "AdamW, learning rate 5e-4, weight decay 1e-4"],
                    ["Scheduler", "OneCycleLR"],
                    ["Loss", "CTCLoss(blank=0, zero_infinity=True)"],
                    ["Kỹ thuật ổn định", "Mixed precision training, gradient clipping 5.0, seed 42"],
                    ["Validation split", "90/10, ưu tiên Scenario-B làm validation để đánh giá trên tình huống khó hơn"],
                ],
                widths=[4.2 * cm, 11.2 * cm],
            ),
            p("5.3. Độ đo", "VNH2"),
            p(
                "Độ đo chính là exact-match accuracy ở mức chuỗi: một mẫu chỉ được tính đúng khi toàn bộ biển số dự đoán "
                "trùng hoàn toàn với ground truth. Đây là độ đo nghiêm ngặt hơn so với accuracy từng ký tự, phù hợp với "
                "ứng dụng thực tế vì sai một ký tự cũng làm biển số không chính xác.",
            ),
            p("5.4. Kết quả ablation", "VNH2"),
            table(
                [
                    ["Thí nghiệm", "STN", "Best validation accuracy"],
                    ["CRNN", "Không", "74.45%"],
                    ["CRNN", "Có", "75.65%"],
                    ["ResTranOCR/ResNet34", "Không", "75.80%"],
                    ["ResTranOCR/ResNet34", "Có", "<b>77.90%</b>"],
                ],
                widths=[5.8 * cm, 3.0 * cm, 5.0 * cm],
            ),
            p(
                "Kết quả cho thấy STN cải thiện cả hai kiến trúc: CRNN tăng 1.20 điểm phần trăm, còn ResTranOCR tăng "
                "2.10 điểm phần trăm. ResTranOCR không STN đã nhỉnh hơn CRNN có STN, chứng tỏ backbone ResNet34 kết hợp "
                "Transformer hữu ích cho việc học quan hệ chuỗi. Cấu hình tốt nhất là ResTranOCR/ResNet34 + STN với "
                "77.90% exact-match accuracy.",
            ),
            p("6. Đánh Giá Và Nhận Xét", "VNH1"),
            p("6.1. Ưu điểm", "VNH2"),
            bullets(
                [
                    "Khai thác trực tiếp 5 frame thay vì chỉ dựa vào một ảnh đơn, nhờ đó tận dụng được thông tin bổ sung giữa các khung hình.",
                    "Attention fusion học trọng số theo chất lượng frame, giúp giảm ảnh hưởng của frame mờ hoặc lệch.",
                    "STN hỗ trợ căn chỉnh hình học và cho cải thiện rõ trong ablation.",
                    "CTC loại bỏ nhu cầu segment ký tự thủ công, phù hợp với nhãn chuỗi biển số.",
                    "Pipeline có hai kiến trúc để so sánh: CRNN đơn giản và ResTranOCR mạnh hơn.",
                    "EDA kiểm tra được tính toàn vẹn dữ liệu, phân bố scenario, loại biển số, ký tự và chất lượng ảnh.",
                ]
            ),
            p("6.2. Hạn chế", "VNH2"),
            bullets(
                [
                    "Best validation accuracy 77.90% vẫn còn sai số đáng kể nếu triển khai ở hệ thống yêu cầu độ chính xác rất cao.",
                    "Mô hình chưa có module super-resolution riêng để tái tạo chi tiết ký tự trước OCR.",
                    "Attention fusion đang cố định 5 frame; nếu số frame thay đổi cần điều chỉnh kiến trúc/dataset loader.",
                    "Exact-match accuracy không chỉ ra loại lỗi theo từng ký tự, nên cần thêm CER hoặc confusion matrix để phân tích sâu hơn.",
                    "Chưa có ensemble hoặc language/format prior riêng cho từng loại biển số Brazilian và Mercosur.",
                ]
            ),
            p("6.3. Hướng phát triển", "VNH2"),
            bullets(
                [
                    "Bổ sung character error rate, per-position accuracy và confusion matrix để biết ký tự nào hay nhầm.",
                    "Thử super-resolution hoặc feature-level temporal alignment trước khi OCR.",
                    "Huấn luyện với pretrained backbone hoặc self-supervised pretraining trên ảnh biển số.",
                    "Dùng beam search có ràng buộc định dạng biển số để cải thiện decoding.",
                ]
            ),
            p("7. Tài Liệu Tham Khảo", "VNH1"),
            bullets(
                [
                    "B. Shi, X. Bai, C. Yao, “An End-to-End Trainable Neural Network for Image-based Sequence Recognition and Its Application to Scene Text Recognition”, IEEE TPAMI, 2017.",
                    "A. Graves et al., “Connectionist Temporal Classification: Labelling Unsegmented Sequence Data with Recurrent Neural Networks”, ICML, 2006.",
                    "M. Jaderberg et al., “Spatial Transformer Networks”, NeurIPS, 2015.",
                    "K. He et al., “Deep Residual Learning for Image Recognition”, CVPR, 2016.",
                    "A. Vaswani et al., “Attention Is All You Need”, NeurIPS, 2017.",
                    "ICPR 2026 Challenge on Low-Resolution License Plate Recognition: https://icpr26lrlpr.github.io/",
                    "Source code project MultiFrame-LPR: README.md, src/models, src/data, src/training và reports/eda_train trong repository.",
                ]
            ),
        ]
    )
    return story


if __name__ == "__main__":
    register_fonts()
    STYLES = styles()
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.55 * cm,
        bottomMargin=1.55 * cm,
        title="Báo cáo tổng kết MultiFrame-LPR",
        author="Lê Ngô Thanh Toàn",
    )
    doc.build(build_story(), onFirstPage=page_number, onLaterPages=page_number)
    print(PDF_PATH)
