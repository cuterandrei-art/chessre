"""Teste pentru serializare/persistenta (nu ating API-ul)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from autoart import storage
from autoart.models import STATUS_APPROVED, Article, Draft


def _sample_draft() -> Draft:
    return Draft(
        topic="Test RI",
        articles={
            "ro": Article(
                language="ro",
                title="Titlu",
                body="Corp.\n\nAl doilea paragraf.",
                summary="Rezumat.",
                hashtags=["#test", "#politica"],
                image_caption="Caption",
                sources=["https://example.org"],
            )
        },
    )


def test_roundtrip_dict():
    d = _sample_draft()
    restored = Draft.from_dict(d.to_dict())
    assert restored.topic == d.topic
    assert restored.articles["ro"].title == "Titlu"
    assert restored.articles["ro"].hashtags == ["#test", "#politica"]


def test_save_and_load(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    d = _sample_draft()
    storage.save(d)
    loaded = storage.load(d.id)
    assert loaded.id == d.id
    assert loaded.articles["ro"].body.startswith("Corp.")


def test_status_transition(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    d = _sample_draft()
    storage.save(d)
    d.status = STATUS_APPROVED
    storage.save(d)
    assert storage.load(d.id).status == STATUS_APPROVED
