"""
Tests: catalog loading (JSON files).

These tests use temporary files (tmp_path),
so the real data folder is never touched.
"""

import pytest

from data import StoreData
from products import Product
from storage import Storage


def test_load_good_file(products_file):
    products = Storage.read_json_file(products_file, {})

    assert len(products) == 2
    assert products["PR101"]["name"] == "Laptop"


def test_missing_file_gives_empty_data(tmp_path):
    products = Storage.read_json_file(tmp_path / "missing.json", {})

    assert products == {}


def test_damaged_file_is_rejected(tmp_path):
    path = tmp_path / "broken.json"

    path.write_text("{ not valid json", encoding="utf-8")

    with pytest.raises(ValueError):
        Storage.read_json_file(path, {})


def test_save_then_load(tmp_path, sample_product):
    # Save one Product object to a temporary folder.
    data = StoreData()

    data.inventory["PR102"] = sample_product

    Storage(data, tmp_path).save_data()

    # Load it into a new, empty StoreData.
    new_data = StoreData()

    Storage(new_data, tmp_path).load_data()

    loaded = new_data.inventory["PR102"]

    assert isinstance(loaded, Product)
    assert loaded.name == "Mouse"
    assert loaded.stock == 50
