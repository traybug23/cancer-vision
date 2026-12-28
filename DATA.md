# Dataset: BreakHis (v1)

## Source
- Name: BreaKHis (Breast Cancer Histopathological Image Classification)
- Obtained from: http://web.inf.ufpr.br/vri/breast-cancer-database
  (download link provided by the authors after a request)
- Downloaded on:28/12/2026
- File: BreaKHis_v1.tar.gz
- SHA-256 of the .tar.gz file:
  d118014cf8a58f6d1fc4571e55efb523c932c85cfba2fb05627e455fc40bd640
  (computed with: sha256sum data/archive/BreaKHis_v1.tar.gz)
- SHA-256 of the decompressed tar stream:
  95d72c33c7f88b9cd305596fe75f8424aa8b5d59d6d5e7311bd98753e7ca7491
  (computed with: pigz -dc BreaKHis_v1.tar.gz | sha256sum)

## Usage terms and citation
- Please cite:
  F. A. Spanhol, L. S. Oliveira, C. Petitjean, L. Heutte,
  "A Dataset for Breast Cancer Histopathological Image Classification,"
  IEEE Transactions on Biomedical Engineering, vol. 63, no. 7, pp. 1455-1462, 2016.
- Educational and research project, not a clinically validated diagnostic system.

## Expected contents (from the paper)
- 7,909 images from 82 patients (2,480 benign, 5,429 malignant)
- 700 x 460 px, RGB, 8-bit PNG; magnifications 40x, 100x, 200x, 400x
- Raw images, no colour normalisation or standardisation

## Local layout
- data/archive/  original archive, never modified
- data/raw/      extracted contents (data/raw/BreaKHis_v1/...), treated as read-only
- data/ is excluded from Git

## Verification log
- Image files found after extraction: 7,909 (matches the paper)
- No duplicate image filenames
- Non-image files shipped with the dataset: process_db_stat.py (two copies)
- Duplicate-content check: 90840a1fae3688ef5b8749c1019fe51dbbd2cee91ace86321e5619e2e78de405  data/raw/BreaKHis_v1/histology_slides/breast/benign/process_db_stat.py
90840a1fae3688ef5b8749c1019fe51dbbd2cee91ace86321e5619e2e78de405  data/raw/BreaKHis_v1/histology_slides/breast/malignant/process_db_stat.py
