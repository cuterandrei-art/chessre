"""Interfata comuna pentru publisheri."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from ..config import Config
from ..models import Draft


@dataclass
class PublishResult:
    platform: str
    ok: bool
    detail: str = ""
    data: dict[str, Any] = field(default_factory=dict)


class Publisher(Protocol):
    name: str

    def publish(self, cfg: Config, draft: Draft) -> PublishResult:
        """Publica draft-ul si returneaza rezultatul."""
        ...
