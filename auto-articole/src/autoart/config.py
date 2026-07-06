"""Incarcarea configuratiei si a secretelor."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

# Radacina proiectului (doua niveluri peste acest fisier: src/autoart/config.py).
ROOT = Path(__file__).resolve().parents[2]


def _load_dotenv(path: Path) -> None:
    """Incarca un .env simplu in os.environ (fara dependinte externe)."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        # Nu suprascrie variabilele deja setate in mediu.
        os.environ.setdefault(key, value)


@dataclass
class Config:
    model: str = "claude-opus-4-8"
    effort: str = "high"
    use_web_search: bool = True
    languages: list[str] = field(default_factory=lambda: ["ro", "en"])
    target_words: int = 800
    topics: list[str] = field(default_factory=list)
    editorial_voice: str = ""
    disclosure: str = ""
    publish: dict[str, Any] = field(default_factory=dict)
    image: dict[str, Any] = field(default_factory=dict)
    image_host: dict[str, Any] = field(default_factory=dict)
    dashboard: dict[str, Any] = field(default_factory=dict)
    batch: dict[str, Any] = field(default_factory=dict)
    autopilot: dict[str, Any] = field(default_factory=dict)

    @property
    def platforms(self) -> list[str]:
        return list(self.publish.get("platforms", []))

    @property
    def require_approval(self) -> bool:
        return bool(self.publish.get("require_approval", True))

    @property
    def image_host_name(self) -> str:
        return str(self.image_host.get("provider", "local"))


def load_config(path: str | Path | None = None) -> Config:
    """Incarca config.yaml (sau config.example.yaml ca fallback) + .env."""
    _load_dotenv(ROOT / ".env")

    if path is None:
        candidate = ROOT / "config.yaml"
        path = candidate if candidate.exists() else ROOT / "config.example.yaml"
    path = Path(path)

    data: dict[str, Any] = {}
    if path.exists():
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    known = {f for f in Config.__dataclass_fields__}
    return Config(**{k: v for k, v in data.items() if k in known})


def require_env(name: str) -> str:
    """Returneaza o variabila de mediu obligatorie sau ridica o eroare clara."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Lipseste variabila de mediu {name}. "
            f"Completeaz-o in .env (vezi .env.example)."
        )
    return value
