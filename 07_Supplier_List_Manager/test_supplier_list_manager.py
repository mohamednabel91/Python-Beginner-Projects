# =============================================================================
# Project     : Supplier List Manager
# File        : test_supplier_list_manager.py
# Description : Unit tests for saving and loading supplier records.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test supplier JSON storage using a temporary file."""

import pytest
import supplier_list_manager_v3 as manager


@pytest.fixture(autouse=True)
def json_file(tmp_path, monkeypatch):
    """Point the program at a temporary file so real data is never touched."""
    path = tmp_path / "suppliers.json"
    monkeypatch.setattr(manager, "JSON_FILE_PATH", path)
    return path


def set_inputs(monkeypatch, *answers):
    replies = iter(answers)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(replies))


def test_missing_file_returns_empty_list():
    assert manager.load_suppliers() == {}


def test_saved_suppliers_load_back_with_readable_arabic(json_file):
    suppliers = {"شركة النور": {"category": "logistics", "status": "Approved"}}
    manager.save_suppliers(suppliers)
    assert manager.load_suppliers() == suppliers
    assert "شركة النور" in json_file.read_text(encoding="utf-8")


def test_damaged_file_stops_program_and_is_not_changed(json_file):
    json_file.write_text("{bad", encoding="utf-8")
    with pytest.raises(SystemExit, match="damaged"):
        manager.load_suppliers()
    assert json_file.read_text(encoding="utf-8") == "{bad"


def test_add_supplier_is_saved(monkeypatch):
    set_inputs(monkeypatch, "Acme", "Freight", "pending")
    manager.add_supplier({})
    assert manager.load_suppliers() == {
        "acme": {"category": "freight", "status": "Pending"}
    }


def test_update_supplier_is_saved(monkeypatch):
    suppliers = {"acme": {"category": "freight", "status": "Pending"}}
    manager.save_suppliers(suppliers)
    set_inputs(monkeypatch, "acme", "approved")
    manager.update_supplier(suppliers)
    assert manager.load_suppliers()["acme"]["status"] == "Approved"


def test_delete_supplier_is_saved(monkeypatch):
    suppliers = {"acme": {"category": "freight", "status": "Pending"}}
    manager.save_suppliers(suppliers)
    set_inputs(monkeypatch, "acme")
    manager.delete_supplier(suppliers)
    assert manager.load_suppliers() == {}
