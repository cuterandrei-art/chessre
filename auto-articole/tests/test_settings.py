"""Teste pentru pagina de Setari si scrierea in .env."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from autoart import settings, storage


def test_set_and_read_env(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    monkeypatch.setattr(settings, "ENV_PATH", env)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    settings.set_env({"ANTHROPIC_API_KEY": "sk-ant-test123"})
    data = settings.read_env()
    assert data["ANTHROPIC_API_KEY"] == "sk-ant-test123"
    # Se aplica si in mediul curent, fara restart.
    import os

    assert os.environ["ANTHROPIC_API_KEY"] == "sk-ant-test123"


def test_update_keeps_other_keys(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("ANTHROPIC_API_KEY=vechi\nIMGBB_API_KEY=abc\n", encoding="utf-8")
    monkeypatch.setattr(settings, "ENV_PATH", env)

    settings.set_env({"ANTHROPIC_API_KEY": "nou"})
    data = settings.read_env()
    assert data["ANTHROPIC_API_KEY"] == "nou"
    assert data["IMGBB_API_KEY"] == "abc"  # nu s-a pierdut


def test_mask():
    assert settings.mask("") == ""
    assert settings.mask("sk-ant-1234567") == "sk-a…67"


def test_settings_page_saves(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path / "drafts")
    monkeypatch.setattr(settings, "ENV_PATH", tmp_path / ".env")
    monkeypatch.delenv("DASHBOARD_PASSWORD", raising=False)

    from autoart.web import create_app

    client = create_app().test_client()
    assert client.get("/settings").status_code == 200
    client.post("/settings", data={"ANTHROPIC_API_KEY": "sk-ant-fromweb"})
    assert settings.read_env()["ANTHROPIC_API_KEY"] == "sk-ant-fromweb"
