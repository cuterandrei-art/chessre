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

import os
from pathlib import Path

import requests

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
        return f"{art.title}\n\n{art.summary}\n\n{tags}".strip()

    def _image_url(self, draft: Draft) -> str:
        base = os.environ.get("PUBLIC_IMAGE_BASE_URL", "").rstrip("/")
        if not draft.image_path:
            raise RuntimeError("Draft-ul nu are imagine. Ruleaza generarea cardului intai.")
        if not base:
            raise RuntimeError(
                "PUBLIC_IMAGE_BASE_URL lipseste. Instagram are nevoie de un URL public "
                "pentru imagine (vezi README)."
            )
        return f"{base}/{Path(draft.image_path).name}"

    def publish(self, cfg: Config, draft: Draft) -> PublishResult:
        token = require_env("IG_ACCESS_TOKEN")
        ig_user = require_env("IG_BUSINESS_ACCOUNT_ID")
        caption = self._caption(cfg, draft)
        image_url = self._image_url(draft)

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
