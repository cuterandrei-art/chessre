"""Persistenta simpla a draft-urilor pe disc, in fisiere JSON."""
from __future__ import annotations

import json
from pathlib import Path

from .config import ROOT
from .models import Draft

DATA_DIR = ROOT / "data" / "drafts"


def _path_for(draft_id: str) -> Path:
    return DATA_DIR / f"{draft_id}.json"


def save(draft: Draft) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    draft.touch()
    path = _path_for(draft.id)
    path.write_text(
        json.dumps(draft.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return path


def load(draft_id: str) -> Draft:
    path = _path_for(draft_id)
    if not path.exists():
        raise FileNotFoundError(f"Nu exista draft cu id {draft_id!r}")
    return Draft.from_dict(json.loads(path.read_text(encoding="utf-8")))


def list_drafts() -> list[Draft]:
    if not DATA_DIR.exists():
        return []
    drafts = [
        Draft.from_dict(json.loads(p.read_text(encoding="utf-8")))
        for p in DATA_DIR.glob("*.json")
    ]
    return sorted(drafts, key=lambda d: d.created_at, reverse=True)
