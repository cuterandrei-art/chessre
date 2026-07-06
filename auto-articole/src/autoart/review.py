"""Fluxul de aprobare umana: aprobare / respingere a draft-urilor."""
from __future__ import annotations

from . import storage
from .models import STATUS_APPROVED, STATUS_REJECTED, Draft


def approve(draft_id: str) -> Draft:
    draft = storage.load(draft_id)
    draft.status = STATUS_APPROVED
    storage.save(draft)
    return draft


def reject(draft_id: str) -> Draft:
    draft = storage.load(draft_id)
    draft.status = STATUS_REJECTED
    storage.save(draft)
    return draft
