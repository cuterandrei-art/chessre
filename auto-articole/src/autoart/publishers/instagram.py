"""Publicare pe Instagram prin Graph API (cont Business/Creator).

Flux Graph API:
  1. POST /{ig_user_id}/media          -> creeaza containerul (image_url + caption)
  2. POST /{ig_user_id}/media_publish  -> publica containerul

IMPORTANT: Instagram cere ca imaginea sa fie accesibila la un URL PUBLIC (https).
Nu accepta upload direct de fisier. De aceea imaginea generata local trebuie
gazduita undeva public (S3, un server static, GitHub Pages etc.) si adresa ei
construita din PUBLIC_IMAGE_BASE_URL. Vezi README.
"""
from __future__ import annotations

import requests

from .. import imagehost
from ..config import Config, require_env
from ..models import Draft
from .base import PublishResult

GRAPH = "https://graph.facebook.com/v21.0"


class InstagramPublisher:
    name = "instagram"

    def _caption(self, cfg: Config, draft: Draft) -> str:
        lang = cfg.languages[0] if cfg.languages else next(iter(draft.articles))
        art = draft.articles.get(lang) or next(iter(draft.articles.values()))
        tags = " ".join(art.hashtags)
        parts = [art.title, art.summary, tags]
        if cfg.disclosure:
            parts.append(cfg.disclosure)
        return "\n\n".join(p for p in parts if p).strip()

    def publish(self, cfg: Config, draft: Draft) -> PublishResult:
        token = require_env("IG_ACCESS_TOKEN")
        ig_user = require_env("IG_BUSINESS_ACCOUNT_ID")
        if not draft.image_path:
            return PublishResult(self.name, False, "draft-ul nu are imagine")
        caption = self._caption(cfg, draft)
        # Urca imaginea la un URL public (Instagram nu accepta upload de fisier).
        image_url = imagehost.upload(cfg, draft.image_path)

        # 1. Container
        create = requests.post(
            f"{GRAPH}/{ig_user}/media",
            data={"image_url": image_url, "caption": caption, "access_token": token},
            timeout=60,
        )
        if not create.ok:
            return PublishResult(self.name, False, f"creare container esuata: {create.text}")
        container_id = create.json().get("id")

        # 2. Publish
        publish = requests.post(
            f"{GRAPH}/{ig_user}/media_publish",
            data={"creation_id": container_id, "access_token": token},
            timeout=60,
        )
        if not publish.ok:
            return PublishResult(self.name, False, f"publicare esuata: {publish.text}")

        media_id = publish.json().get("id")
        return PublishResult(
            self.name, True, "publicat", {"media_id": media_id, "container_id": container_id}
        )
