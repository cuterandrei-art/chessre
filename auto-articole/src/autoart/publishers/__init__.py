"""Publisheri per platforma."""
from .base import Publisher, PublishResult
from .instagram import InstagramPublisher
from .patreon import PatreonPublisher

__all__ = [
    "Publisher",
    "PublishResult",
    "InstagramPublisher",
    "PatreonPublisher",
    "get_publisher",
]


def get_publisher(name: str) -> Publisher:
    mapping = {
        "instagram": InstagramPublisher,
        "patreon": PatreonPublisher,
    }
    if name not in mapping:
        raise ValueError(f"Platforma necunoscuta: {name!r}")
    return mapping[name]()
