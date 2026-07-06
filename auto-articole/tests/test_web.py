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


def test_edit_action(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.delenv("DASHBOARD_PASSWORD", raising=False)
    d = _draft()
    d.status = "approved"
    storage.save(d)

    from autoart.web import create_app

    client = create_app().test_client()
    # Pagina de editare se incarca.
    assert client.get(f"/d/{d.id}/edit").status_code == 200
    # Salvarea modifica textul si reseteaza statusul la draft.
    client.post(
        f"/d/{d.id}/edit",
        data={
            "title_ro": "Titlu nou",
            "summary_ro": "Rezumat nou",
            "body_ro": "Corp modificat",
            "hashtags_ro": "#unu #doi",
            "caption_ro": "Cap nou",
        },
    )
    loaded = storage.load(d.id)
    assert loaded.articles["ro"].title == "Titlu nou"
    assert loaded.articles["ro"].hashtags == ["#unu", "#doi"]
    assert loaded.status == "draft"
