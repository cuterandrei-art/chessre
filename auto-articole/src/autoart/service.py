"""Operatii de nivel inalt, reutilizate de CLI, scheduler si dashboard."""
from __future__ import annotations

from . import history, storage
from .config import Config
from .generator import generate
from .imagegen import render_card
from .models import Draft
from .publishers import get_publisher


def create_draft(cfg: Config, topic: str | None = None, avoid_recent: int = 20) -> Draft:
    """Genereaza un draft, ii ataseaza cardul de imagine si il salveaza."""
    avoid = history.recent_titles(avoid_recent) if avoid_recent else []
    draft = generate(cfg, topic=topic, avoid=avoid)
    lang = cfg.languages[0] if cfg.languages else next(iter(draft.articles))
    art = draft.articles.get(lang) or next(iter(draft.articles.values()))
    draft.image_path = str(render_card(cfg, art, draft.id))
    storage.save(draft)
    return draft


def publish_draft(cfg: Config, draft: Draft, platforms: list[str] | None = None) -> bool:
    """Publica un draft pe platformele date. Returneaza True daca totul a reusit."""
    targets = platforms or cfg.platforms
    any_fail = False
    for name in targets:
        name = name.strip()
        try:
            result = get_publisher(name).publish(cfg, draft)
            draft.published[name] = {
                "ok": result.ok, "detail": result.detail, "data": result.data,
            }
            any_fail = any_fail or not result.ok
        except Exception as exc:  # noqa: BLE001 - raportam per platforma
            draft.published[name] = {"ok": False, "detail": str(exc)}
            any_fail = True
    if not any_fail:
        draft.status = "published"
    storage.save(draft)
    return not any_fail
