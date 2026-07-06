"""Modele de date: articolul si draft-ul."""
from __future__ import annotations

import time
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any


# Statusuri posibile ale unui draft in fluxul de aprobare.
STATUS_DRAFT = "draft"          # generat, asteapta review
STATUS_APPROVED = "approved"    # aprobat de om, gata de publicare
STATUS_REJECTED = "rejected"    # respins
STATUS_PUBLISHED = "published"  # postat online


@dataclass
class Article:
    """Continutul unui articol intr-o singura limba."""
    language: str
    title: str
    body: str
    summary: str
    hashtags: list[str] = field(default_factory=list)
    image_caption: str = ""
    sources: list[str] = field(default_factory=list)


@dataclass
class Draft:
    """Un articol generat, in una sau mai multe limbi, cu stare de aprobare."""
    topic: str
    articles: dict[str, Article]  # cheie = codul limbii (ro/en)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    status: str = STATUS_DRAFT
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    # Rezultatele publicarii per platforma, ex. {"instagram": {...}}.
    published: dict[str, Any] = field(default_factory=dict)
    image_path: str | None = None

    def touch(self) -> None:
        self.updated_at = time.time()

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        # asdict transforma deja Article-urile in dict-uri.
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Draft":
        articles = {
            lang: Article(**art) for lang, art in data.get("articles", {}).items()
        }
        payload = {**data, "articles": articles}
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in payload.items() if k in known})
