import pytest
import json
from pathlib import Path
import src.cache as cache

# python -m pytest tests/test_cache.py

def test_save_cache(tmp_path,fake_response,monkeypatch):
    monkeypatch.setattr(cache,"cache_dir",lambda: tmp_path)
    cache.save_data("fake_path",fake_response)

    with open (tmp_path / "fake_path.json","r") as tf:
        assert json.load(tf) == fake_response

def test_load_cache(tmp_path,fake_response,monkeypatch):
    monkeypatch.setattr(cache,"cache_dir",lambda: tmp_path)
    (tmp_path/"fake_path.json").write_text(json.dumps(fake_response),encoding="UTF-8")
    assert cache.load_data("fake_path") == fake_response

def test_cache_does_not_exist(tmp_path,monkeypatch):
    monkeypatch.setattr(cache,"cache_dir",lambda:tmp_path)
    assert cache.load_data(tmp_path / "path_does_not_exist") is None