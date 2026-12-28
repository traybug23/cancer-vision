"""Turn the BreaKHis folder tree into a metadata table (one row per image).

Expected layout:
  .../<class>/SOB/<subtype>/<slide folder>/<magnification>X/<file>.png
  e.g. .../benign/SOB/adenosis/SOB_B_A_14-22549CD/100X/SOB_B_A-14-22549CD-100-028.png
"""

import re
from pathlib import Path

import pandas as pd

CLASS_CODES = {"B": "benign", "M": "malignant"}

# subtype code -> (class code it must belong to, folder name)
SUBTYPES = {
    "A": ("B", "adenosis"),
    "F": ("B", "fibroadenoma"),
    "PT": ("B", "phyllodes_tumor"),
    "TA": ("B", "tubular_adenoma"),
    "DC": ("M", "ductal_carcinoma"),
    "LC": ("M", "lobular_carcinoma"),
    "MC": ("M", "mucinous_carcinoma"),
    "PC": ("M", "papillary_carcinoma"),
}

# slide token such as "22549CD": digits first, then optional capital letters
SLIDE_TOKEN = re.compile(r"(\d+)([A-Z]*)")


def parse_filename(path):
    """Parse one BreaKHis image path into a dict of metadata fields.

    Raises ValueError if the path does not match the expected layout, or if
    the filename and the folders it sits in disagree.
    """
    p = Path(path)
    if p.suffix.lower() != ".png":
        raise ValueError(f"Not a .png file: {path}")

    # --- 1. split the filename: SOB_B_A-14-22549CD-100-028 ---
    pieces = p.stem.split("-")
    if len(pieces) != 5:
        raise ValueError(
            f"Expected 5 dash-separated pieces in filename, found {len(pieces)}: {path}"
        )
    prefix, year_str, slide_token, mag_str, img_str = pieces

    prefix_parts = prefix.split("_")
    if len(prefix_parts) != 3:
        raise ValueError(f"Expected prefix like SOB_B_A, got '{prefix}': {path}")
    biopsy, class_code, subtype_code = prefix_parts

    if biopsy != "SOB":
        raise ValueError(f"Unexpected biopsy code '{biopsy}': {path}")
    if class_code not in CLASS_CODES:
        raise ValueError(f"Unknown class code '{class_code}': {path}")
    if subtype_code not in SUBTYPES:
        raise ValueError(f"Unknown subtype code '{subtype_code}': {path}")

    subtype_class, subtype_name = SUBTYPES[subtype_code]
    if subtype_class != class_code:
        raise ValueError(
            f"Subtype '{subtype_code}' does not belong to class '{class_code}': {path}"
        )

    # --- 2. slide token -> slide_id and case_id ---
    match = SLIDE_TOKEN.fullmatch(slide_token)
    if match is None:
        raise ValueError(f"Unexpected slide token '{slide_token}': {path}")
    digits = match.group(1)
    slide_id = f"{year_str}-{slide_token}"  # e.g. 14-22549CD
    case_id = f"{year_str}-{digits}"        # e.g. 14-22549

    # --- 3. numeric fields ---
    try:
        year = int(year_str)
        magnification = int(mag_str)
        image_number = int(img_str)
    except ValueError:
        raise ValueError(f"Non-numeric year/magnification/image number: {path}") from None

    # --- 4. cross-check against the folders ---
    parts = p.parts
    if len(parts) < 6:
        raise ValueError(f"Path too short to contain the expected folders: {path}")
    mag_folder, slide_folder, subtype_folder, biopsy_folder, class_folder = (
        parts[-2], parts[-3], parts[-4], parts[-5], parts[-6],
    )

    if class_folder != CLASS_CODES[class_code]:
        raise ValueError(f"Class folder '{class_folder}' vs filename code '{class_code}': {path}")
    if biopsy_folder != biopsy:
        raise ValueError(f"Biopsy folder '{biopsy_folder}' vs filename '{biopsy}': {path}")
    if subtype_folder != subtype_name:
        raise ValueError(f"Subtype folder '{subtype_folder}' vs expected '{subtype_name}': {path}")
    expected_slide_folder = f"{prefix}_{year_str}-{slide_token}"
    if slide_folder != expected_slide_folder:
        raise ValueError(
            f"Slide folder '{slide_folder}' vs expected '{expected_slide_folder}': {path}"
        )
    if mag_folder != f"{magnification}X":
        raise ValueError(f"Magnification folder '{mag_folder}' vs filename '{mag_str}': {path}")

    return {
        "path": str(p),
        "class_label": CLASS_CODES[class_code],
        "subtype_code": subtype_code,
        "subtype_name": subtype_name,
        "year": year,
        "slide_id": slide_id,
        "case_id": case_id,
        "magnification": magnification,
        "image_number": image_number,
    }


def build_metadata(root):
    """Return a DataFrame with one row per .png under `root`.

    The `path` column is stored relative to `root`, so the table still works
    if the project moves to another machine. Every problem file is collected
    and reported together, so you can fix them in one pass.
    """
    root = Path(root)
    files = sorted(f for f in root.rglob("*") if f.suffix.lower() == ".png")
    if not files:
        raise ValueError(f"No .png files found under {root}")

    rows, errors = [], []
    for f in files:
        try:
            row = parse_filename(f)
        except ValueError as err:
            errors.append(str(err))
            continue
        row["path"] = str(f.relative_to(root))
        rows.append(row)

    if errors:
        shown = "\n".join(errors[:10])
        raise ValueError(f"{len(errors)} file(s) failed to parse. First ones:\n{shown}")

    return pd.DataFrame(rows).sort_values("path").reset_index(drop=True)