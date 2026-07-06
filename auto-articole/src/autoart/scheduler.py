"""Generare in lot, pentru automatizare (cron / GitHub Actions).

Nu publica nimic - doar produce draft-uri care asteapta aprobarea ta.
"""
from __future__ import annotations

from .config import Config, load_config
from .log import get_logger
from .models import Draft
from .service import create_draft

log = get_logger(__name__)


def run_batch(cfg: Config | None = None) -> list[Draft]:
    """Genereaza `batch.count` draft-uri, evitand subiectele recente."""
    cfg = cfg or load_config()
    count = int(cfg.batch.get("count", 1))
    avoid = int(cfg.batch.get("avoid_recent", 20))
    drafts: list[Draft] = []
    for i in range(count):
        log.info("Generez draft %d/%d...", i + 1, count)
        try:
            draft = create_draft(cfg, avoid_recent=avoid)
            drafts.append(draft)
            log.info("  -> %s: %s", draft.id, draft.topic)
        except Exception as exc:  # noqa: BLE001
            log.error("  esec la generare: %s", exc)
    return drafts


if __name__ == "__main__":
    made = run_batch()
    print(f"Generate {len(made)} draft-uri. Aproba-le din dashboard sau CLI.")
