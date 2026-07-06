"""Teste pentru gazduirea imaginilor (fara retea)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from autoart import imagehost
from autoart.config import Config


def _png(tmp_path: Path) -> Path:
    p = tmp_path / "card.png"
    p.write_bytes(b"\x89PNG\r\n\x1a\n")  # antet PNG minimal
    return p


def test_local_needs_base_url(tmp_path, monkeypatch):
    monkeypatch.delenv("PUBLIC_IMAGE_BASE_URL", raising=False)
    cfg = Config(image_host={"provider": "local"})
    with pytest.raises(imagehost.ImageHostError):
        imagehost.upload(cfg, _png(tmp_path))


def test_local_builds_url(tmp_path, monkeypatch):
    monkeypatch.setenv("PUBLIC_IMAGE_BASE_URL", "https://cdn.example.com/img/")
    cfg = Config(image_host={"provider": "local"})
    url = imagehost.upload(cfg, _png(tmp_path))
    assert url == "https://cdn.example.com/img/card.png"


def test_unknown_provider(tmp_path):
    cfg = Config(image_host={"provider": "nope"})
    with pytest.raises(imagehost.ImageHostError):
        imagehost.upload(cfg, _png(tmp_path))
