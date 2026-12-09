import json

import memory.session_store as store_module
from memory.session_store import SessionStore


def make_store(tmp_path, monkeypatch):
    monkeypatch.setattr(store_module, "SESSION_FILE", str(tmp_path / "output.json"))
    return SessionStore()


def test_set_and_get(tmp_path, monkeypatch):
    store = make_store(tmp_path, monkeypatch)
    store.set("planner", {"confidence": 0.8})
    assert store.get("planner") == {"confidence": 0.8}


def test_get_missing_key_returns_empty_dict(tmp_path, monkeypatch):
    store = make_store(tmp_path, monkeypatch)
    assert store.get("nothing") == {}


def test_set_writes_to_disk(tmp_path, monkeypatch):
    store = make_store(tmp_path, monkeypatch)
    store.set("issue_reader", {"title": "Bug"})
    saved = json.loads((tmp_path / "output.json").read_text())
    assert saved == {"issue_reader": {"title": "Bug"}}


def test_clear_empties_store(tmp_path, monkeypatch):
    store = make_store(tmp_path, monkeypatch)
    store.set("a", {"x": 1})
    store.clear()
    assert store.get_all() == {}
    assert json.loads((tmp_path / "output.json").read_text()) == {}


def test_summary_contains_uppercase_keys(tmp_path, monkeypatch):
    store = make_store(tmp_path, monkeypatch)
    store.set("planner", {"steps": 3})
    assert "[PLANNER]" in store.summary()
