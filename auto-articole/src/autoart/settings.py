"""Citirea si scrierea cheilor din .env — ca sa le poti pune din interfata web,
fara sa atingi cod."""
from __future__ import annotations

import os

from .config import ROOT

ENV_PATH = ROOT / ".env"

# Campurile pe care le poti completa din pagina de Setari.
FIELDS = [
    {
        "key": "ANTHROPIC_API_KEY",
        "label": "Cheia Anthropic (OBLIGATORIE — ca sa scrie articolele)",
        "help": "O iei de la console.anthropic.com → API Keys. Incepe cu sk-ant-...",
    },
    {
        "key": "IG_ACCESS_TOKEN",
        "label": "Instagram — token de acces",
        "help": "Doar daca vrei sa postezi pe Instagram.",
    },
    {
        "key": "IG_BUSINESS_ACCOUNT_ID",
        "label": "Instagram — ID cont Business",
        "help": "Numeric. Din contul tau de dezvoltator Instagram/Facebook.",
    },
    {
        "key": "IMGBB_API_KEY",
        "label": "imgbb — cheie pentru gazduirea imaginilor",
        "help": "Gratuit de la imgbb.com. Necesar ca imaginea sa ajunga pe Instagram.",
    },
    {
        "key": "PATREON_ACCESS_TOKEN",
        "label": "Patreon — token (optional)",
        "help": "Pentru validarea contului. Postarea pe Patreon ramane copy-paste.",
    },
    {
        "key": "DASHBOARD_PASSWORD",
        "label": "Parola pentru acest panou (optional)",
        "help": "Daca o setezi, panoul cere parola la intrare.",
    },
]


def read_env() -> dict[str, str]:
    """Citeste perechile din .env."""
    out: dict[str, str] = {}
    if not ENV_PATH.exists():
        return out
    for raw in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        out[key.strip()] = value.strip().strip('"').strip("'")
    return out


def mask(value: str) -> str:
    """Ascunde valoarea unei chei (ex. 'sk-a…3f')."""
    if not value:
        return ""
    if len(value) <= 6:
        return "•••"
    return f"{value[:4]}…{value[-2:]}"


def set_env(updates: dict[str, str]) -> None:
    """Scrie/actualizeaza cheile in .env si in mediul curent (fara restart)."""
    # Creeaza .env din exemplu daca lipseste.
    if not ENV_PATH.exists():
        example = ROOT / ".env.example"
        ENV_PATH.write_text(
            example.read_text(encoding="utf-8") if example.exists() else "",
            encoding="utf-8",
        )

    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    present: set[str] = set()
    for i, raw in enumerate(lines):
        stripped = raw.strip()
        if "=" in stripped and not stripped.startswith("#"):
            key = stripped.split("=", 1)[0].strip()
            if key in updates:
                lines[i] = f"{key}={updates[key]}"
                present.add(key)
    for key, value in updates.items():
        if key not in present:
            lines.append(f"{key}={value}")

    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Aplica imediat in procesul curent, ca sa nu fie nevoie de repornire.
    for key, value in updates.items():
        os.environ[key] = value
