"""Publicare pe Patreon.

NOTA HONESTA DESPRE API: Patreon NU ofera un endpoint public stabil pentru
CREAREA de postari. API-ul lor v2 este in principal read-only pentru postari
(citire campanie, membri, postari existente). De aceea acest publisher:

  - genereaza un EXPORT gata de publicat (markdown) in `out/`, pe care il lipesti
    in editorul Patreon cu un singur copy-paste;
  - daca ai un PATREON_ACCESS_TOKEN, verifica accesul la campanie (validare token),
    ca sa stii ca integrarea de citire functioneaza.

Cand/daca Patreon deschide un endpoint de creare postari, corpul `_try_api_post`
poate fi completat fara sa schimbi restul fluxului.
"""
from __future__ import annotations

import os
from pathlib import Path

import requests

from ..config import ROOT, Config
from ..models import Draft
from .base import PublishResult

API = "https://www.patreon.com/api/oauth2/v2"
OUT_DIR = ROOT / "out"


class PatreonPublisher:
    name = "patreon"

    def _export_markdown(self, cfg: Config, draft: Draft) -> Path:
        lang = cfg.languages[0] if cfg.languages else next(iter(draft.articles))
        art = draft.articles.get(lang) or next(iter(draft.articles.values()))
        tags = " ".join(art.hashtags)
        parts = [f"# {art.title}", "", art.body, ""]
        if art.sources:
            parts += ["---", "**Surse:**", *[f"- {s}" for s in art.sources], ""]
        if tags:
            parts.append(tags)
        if cfg.disclosure:
            parts += ["", f"_{cfg.disclosure}_"]
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        path = OUT_DIR / f"{draft.id}_patreon_{lang}.md"
        path.write_text("\n".join(parts), encoding="utf-8")
        return path

    def _check_token(self) -> str:
        token = os.environ.get("PATREON_ACCESS_TOKEN")
        if not token:
            return "fara token (doar export local)"
        try:
            r = requests.get(
                f"{API}/identity",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30,
            )
            return "token valid" if r.ok else f"token invalid: {r.status_code}"
        except requests.RequestException as exc:  # pragma: no cover - retea
            return f"verificare token esuata: {exc}"

    def publish(self, cfg: Config, draft: Draft) -> PublishResult:
        export = self._export_markdown(cfg, draft)
        token_status = self._check_token()
        return PublishResult(
            self.name,
            ok=True,
            detail=(
                f"export pregatit ({token_status}). "
                f"Lipeste continutul din {export.name} in Patreon."
            ),
            data={"export_path": str(export), "token": token_status},
        )
