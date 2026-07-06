"""Istoric de subiecte, ca sa nu repetam aceleasi teme."""
from __future__ import annotations

from . import storage


def recent_titles(limit: int = 20) -> list[str]:
    """Titlurile si subiectele ultimelor `limit` draft-uri (orice limba)."""
    seen: list[str] = []
    for draft in storage.list_drafts()[:limit]:
        seen.append(draft.topic)
        for art in draft.articles.values():
            if art.title:
                seen.append(art.title)
    # Deduplica pastrand ordinea.
    out: list[str] = []
    for item in seen:
        if item and item not in out:
            out.append(item)
    return out
