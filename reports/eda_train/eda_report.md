# MultiFrame-LPR Train Data EDA

- Data root: `data/train`
- Tracks: 20,000
- Images: 200,000
- LR images: 100,000
- HR images: 100,000
- Unique plate labels: 16,946

## Data Integrity

- Tracks with exactly 5 LR frames: 20,000 (100.00%)
- Tracks with exactly 5 HR frames: 20,000 (100.00%)
- Missing/invalid annotations: 0
- Empty labels: 0
- Labels with chars outside 0-9/A-Z: 0
- Image read errors: 0

## Scenario And Plate Type

| scenario   | plate_type | tracks |
| ---------- | ---------- | ------ |
| Scenario-A | Brazilian  | 5000   |
| Scenario-A | Mercosur   | 5000   |
| Scenario-B | Brazilian  | 2000   |
| Scenario-B | Mercosur   | 8000   |

## Plate Text

- Label length range: 7 to 7
- Label length mean/median: 7.00 / 7.00
- Labels appearing in multiple tracks: 1,646

Top repeated labels:
| label   | tracks |
| ------- | ------ |
| BCN4394 | 11     |
| GBY3088 | 10     |
| BBY9145 | 10     |
| ADO6225 | 9      |
| FOE5414 | 8      |
| AVY6553 | 8      |
| ITU4741 | 8      |
| AWK4742 | 8      |
| BAK6863 | 8      |
| AJD4515 | 8      |
| AWE8943 | 8      |
| BCM5319 | 8      |
| AZQ1492 | 8      |
| AOU9039 | 8      |
| BCG1743 | 8      |
| BEN4773 | 8      |
| RAE7318 | 7      |
| BCQ6773 | 7      |
| FKE7908 | 7      |
| DFY2533 | 7      |

Character counts:
| char | count | share                |
| ---- | ----- | -------------------- |
| 0    | 6135  | 0.043821428571428574 |
| 1    | 6733  | 0.048092857142857146 |
| 2    | 6848  | 0.048914285714285716 |
| 3    | 6957  | 0.04969285714285714  |
| 4    | 6822  | 0.04872857142857143  |
| 5    | 6815  | 0.048678571428571425 |
| 6    | 6480  | 0.046285714285714284 |
| 7    | 7023  | 0.05016428571428572  |
| 8    | 6549  | 0.046778571428571426 |
| 9    | 6638  | 0.047414285714285714 |
| A    | 9526  | 0.06804285714285714  |
| B    | 8694  | 0.0621               |
| C    | 3622  | 0.025871428571428573 |
| D    | 3654  | 0.0261               |
| E    | 4344  | 0.03102857142857143  |
| F    | 3264  | 0.023314285714285714 |
| G    | 2529  | 0.018064285714285713 |
| H    | 3220  | 0.023                |
| I    | 2788  | 0.019914285714285714 |
| J    | 2486  | 0.017757142857142857 |
| K    | 1156  | 0.008257142857142857 |
| L    | 1228  | 0.00877142857142857  |
| M    | 1403  | 0.010021428571428572 |
| N    | 1206  | 0.008614285714285715 |
| O    | 1421  | 0.01015              |
| P    | 1639  | 0.011707142857142857 |
| Q    | 2260  | 0.016142857142857143 |
| R    | 2874  | 0.020528571428571427 |
| S    | 2987  | 0.021335714285714284 |
| T    | 2489  | 0.01777857142857143  |
| U    | 1516  | 0.010828571428571429 |
| V    | 1459  | 0.010421428571428571 |
| W    | 1587  | 0.011335714285714286 |
| X    | 1849  | 0.013207142857142857 |
| Y    | 1913  | 0.013664285714285714 |
| Z    | 1886  | 0.013471428571428572 |

## Image Properties

Image dimensions:
| image_kind | width | height | images |
| ---------- | ----- | ------ | ------ |
| hr         | 58    | 29     | 415    |
| hr         | 57    | 28     | 398    |
| hr         | 112   | 39     | 390    |
| hr         | 118   | 41     | 373    |
| hr         | 115   | 40     | 369    |
| hr         | 58    | 28     | 367    |
| hr         | 59    | 29     | 364    |
| hr         | 111   | 39     | 364    |
| hr         | 113   | 40     | 364    |
| hr         | 116   | 40     | 358    |
| hr         | 57    | 29     | 354    |
| hr         | 114   | 40     | 352    |
| hr         | 116   | 41     | 346    |
| hr         | 117   | 41     | 346    |
| hr         | 114   | 39     | 345    |
| lr         | 45    | 17     | 2028   |
| lr         | 45    | 18     | 1930   |
| lr         | 44    | 17     | 1844   |
| lr         | 46    | 18     | 1804   |
| lr         | 46    | 17     | 1666   |
| lr         | 48    | 19     | 1586   |
| lr         | 47    | 18     | 1546   |
| lr         | 43    | 17     | 1511   |
| lr         | 49    | 19     | 1414   |
| lr         | 48    | 18     | 1345   |
| lr         | 47    | 17     | 1344   |
| lr         | 49    | 18     | 1341   |
| lr         | 50    | 20     | 1308   |
| lr         | 34    | 18     | 1194   |
| lr         | 33    | 18     | 1156   |

### LR Quality

- `mean_luma`: min 13.93, p05 48.47, median 102.04, p95 155.63, max 227.00, mean 103.28
- `std_luma`: min 8.48, p05 32.99, median 70.17, p95 92.46, max 109.24, mean 67.55
- `sharpness`: min 23.79, p05 587.56, median 4050.98, p95 8434.57, max 15870.33, mean 4195.57
- `file_size`: min 755.00, p05 946.00, median 1365.00, p95 2921.00, max 4663.00, mean 1652.85

### HR Quality

- `mean_luma`: min 22.87, p05 61.34, median 112.75, p95 167.86, max 236.77, mean 113.92
- `std_luma`: min 16.36, p05 45.51, median 74.07, p95 92.07, max 107.55, mean 72.03
- `sharpness`: min 29.29, p05 958.83, median 3297.37, p95 7136.05, max 12338.69, mean 3577.42
- `file_size`: min 1398.00, p05 2185.00, median 4132.00, p95 11027.00, max 15937.00, mean 5157.61

## Generated Files

- `tracks.csv`
- `images.csv`
- `tracks_by_scenario.png`
- `tracks_by_plate_type.png`
- `label_length_distribution.png`
- `char_frequency.png`
- `image_quality_histograms.png`
- `sample_lr_montage.png`
