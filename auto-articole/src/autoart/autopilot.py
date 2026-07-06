"""Pilot automat: descopera subiect -> scrie articol -> (optional) publica.

Postarea automata e un pas deliberat:
  - `publish=False` (implicit): produce un draft care asteapta aprobarea ta.
  - `publish=True`: publica automat. Permis doar daca:
      * apelul e explicit (ai rulat `auto --publish`), SAU
      * config-ul are `autopilot.auto_publish: true` (pentru cron nesupravegheat).
Pentru continut politic, postarea fara ochi uman e pe raspunderea ta.
"""
from __future__ import annotations

from . import history
from .config import Config, load_config
from .discover import discover_topic
from .log import get_logger
from .models import STATUS_APPROVED, Draft
from .service import create_draft, publish_draft

log = get_logger(__name__)


def run_once(cfg: Config | None = None, publish: bool = False) -> Draft:
    """Ruleaza o data intreg lantul: descoperire -> scriere -> (optional) postare."""
    cfg = cfg or load_config()
    avoid_n = int(cfg.batch.get("avoid_recent", 20))
    avoid = history.recent_titles(avoid_n)

    topic = discover_topic(cfg, avoid=avoid)
    if not topic:
        log.warning("Nu am gasit un subiect nou; folosesc alegerea implicita.")
    draft = create_draft(cfg, topic=topic, avoid_recent=avoid_n)
    log.info("Articol scris: %s (%s)", draft.id, draft.topic)

    if publish:
        allowed = (not cfg.require_approval) or bool(cfg.autopilot.get("auto_publish"))
        if allowed:
            draft.status = STATUS_APPROVED
            ok = publish_draft(cfg, draft)
            log.info("Publicare automata: %s", "OK" if ok else "cu erori")
        else:
            log.warning(
                "Postarea automata e blocata (autopilot.auto_publish=false). "
                "Draft-ul asteapta aprobarea ta."
            )
    return draft


if __name__ == "__main__":
    d = run_once()
    print(f"Draft creat automat: {d.id} - {d.topic}")
