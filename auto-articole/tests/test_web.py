"""Teste pentru dashboard (fara apel la API-uri externe)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from autoart import storage
from autoart.models import Article, Draft

flask = pytest.importorskip("flask")


def _draft() -> Draft:
    return Draft(
        topic="Test dashboard",
        articles={"ro": Article(language="ro", title="T", body="Corp", summary="R")},
    )


def test_index_and_detail(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.delenv("DASHBOARD_PASSWORD", raising=False)
    d = _draft()
    storage.save(d)

    from autoart.web import create_app

    client = create_app().test_client()

    r = client.get("/")
    assert r.status_code == 200
    assert b"Test dashboard" in r.data

    r = client.get(f"/d/{d.id}")
    assert r.status_code == 200
    assert b"Corp" in r.data


def test_approve_action(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.delenv("DASHBOARD_PASSWORD", raising=False)
    d = _draft()
    storage.save(d)

    from autoart.web import create_app

    client = create_app().test_client()
    client.post(f"/d/{d.id}/approve")
    assert storage.load(d.id).status == "approved"
