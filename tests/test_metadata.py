from pathlib import Path

import pytest

from cancer_vision.metadata import parse_filename

BENIGN = (
    "data/raw/BreaKHis_v1/histology_slides/breast/benign/SOB/adenosis/"
    "SOB_B_A_14-22549CD/100X/SOB_B_A-14-22549CD-100-028.png"
)
MALIGNANT = (
    "data/raw/BreaKHis_v1/histology_slides/breast/malignant/SOB/ductal_carcinoma/"
    "SOB_M_DC_14-12345/40X/SOB_M_DC-14-12345-40-001.png"
)


def test_benign_fields():
    result = parse_filename(BENIGN)
    assert result["class_label"] == "benign"
    assert result["subtype_code"] == "A"
    assert result["subtype_name"] == "adenosis"
    assert result["year"] == 14
    assert result["slide_id"] == "14-22549CD"
    assert result["case_id"] == "14-22549"
    assert result["magnification"] == 100
    assert result["image_number"] == 28


def test_malignant_fields():
    result = parse_filename(MALIGNANT)
    assert result["class_label"] == "malignant"
    assert result["subtype_code"] == "DC"
    assert result["subtype_name"] == "ductal_carcinoma"
    assert result["slide_id"] == "14-12345"
    assert result["case_id"] == "14-12345"
    assert result["magnification"] == 40
    assert result["image_number"] == 1


def test_accepts_path_objects():
    assert parse_filename(Path(BENIGN))["magnification"] == 100


def test_wrong_number_of_pieces():
    bad = BENIGN.replace("-028.png", "-028-extra.png")
    with pytest.raises(ValueError, match="dash-separated"):
        parse_filename(bad)


def test_magnification_folder_mismatch():
    bad = BENIGN.replace("/100X/", "/40X/")
    with pytest.raises(ValueError, match="Magnification folder"):
        parse_filename(bad)


def test_class_folder_mismatch():
    bad = BENIGN.replace("/benign/", "/malignant/")
    with pytest.raises(ValueError, match="Class folder"):
        parse_filename(bad)


def test_unknown_subtype_code():
    bad = BENIGN.replace("SOB_B_A-", "SOB_B_X-")
    with pytest.raises(ValueError, match="Unknown subtype"):
        parse_filename(bad)


def test_not_a_png():
    with pytest.raises(ValueError, match="Not a .png"):
        parse_filename(BENIGN.replace(".png", ".jpg"))