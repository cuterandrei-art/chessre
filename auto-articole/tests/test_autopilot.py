"""Teste pentru pilotul automat (fara apeluri reale la API/retea)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from autoart import autopilot, storage
from autoart.config import Config
from autoart.models import Article, Draft


def _fake_draft() -> Draft:
    return Draft(
        topic="Subiect descoperit",
        articles={"ro": Article(language="ro", title="T", body="Corp", summary="R")},
    )


def _setup(monkeypatch, tmp_path, published_marker):
    """Inlocuieste descoperirea/scrierea/publicarea cu functii false."""
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(autopilot, "discover_topic", lambda cfg, avoid=None: "Subiect descoperit")
    monkeypatch.setattr(autopilot, "create_draft", lambda cfg, topic=None, avoid_recent=20: _fake_draft())

    def fake_publish(cfg, draft, platforms=None):
        published_marker.append(draft.id)
        draft.published["instagram"] = {"ok": True, "detail": "publicat"}
        draft.status = "published"
        return True

    monkeypatch.setattr(autopilot, "publish_draft", fake_publish)


def test_auto_without_publish_leaves_draft(monkeypatch, tmp_path):
    marker = []
    _setup(monkeypatch, tmp_path, marker)
    cfg = Config(publish={"require_approval": True})
    draft = autopilot.run_once(cfg, publish=False)
    assert draft.status == "draft"
    assert marker == []  # nu s-a publicat nimic


def test_auto_publish_blocked_by_approval(monkeypatch, tmp_path):
    marker = []
    _setup(monkeypatch, tmp_path, marker)
    # require_approval=True si auto_publish lipseste -> postarea e blocata
    cfg = Config(publish={"require_approval": True}, autopilot={"auto_publish": False})
    draft = autopilot.run_once(cfg, publish=True)
    assert marker == []
    assert draft.status != "published"


def test_auto_publish_allowed(monkeypatch, tmp_path):
    marker = []
    _setup(monkeypatch, tmp_path, marker)
    cfg = Config(publish={"require_approval": True}, autopilot={"auto_publish": True})
    draft = autopilot.run_once(cfg, publish=True)
    assert marker == [draft.id]  # s-a publicat
    assert draft.status == "published"
