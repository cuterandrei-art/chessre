"""Descoperirea automata de subiecte de actualitate (via web search).

AI-ul cauta pe web stirile/temele importante din ariile configurate si propune
subiecte concrete, actuale, de interes public - evitand ce s-a scris recent.
"""
from __future__ import annotations

from anthropic import Anthropic

from .config import Config
from .llm import WEB_SEARCH_TOOL, collect_text, extract_json, run_message
from .log import get_logger

log = get_logger(__name__)


def _prompt(cfg: Config, n: int, avoid: list[str] | None) -> str:
    themes = "; ".join(cfg.topics) if cfg.topics else "politica si relatii internationale"
    avoid_block = ""
    if avoid:
        joined = "\n".join(f"- {a}" for a in avoid)
        avoid_block = f"\nNU propune aceste subiecte recente:\n{joined}\n"
    return (
        "Cauta pe web si identifica cele mai importante si actuale subiecte de "
        f"interes public din ariile: {themes}.\n"
        "Prefera evenimente din ultimele zile, cu impact real si relevante pentru "
        "cititori din Romania.\n"
        f"{avoid_block}"
        f"Returneaza EXCLUSIV un bloc JSON cu {n} subiecte concrete (nu teme "
        "generale), fiecare o propozitie clara:\n"
        '```json\n{"topics": ["subiect concret 1", "subiect concret 2"]}\n```'
    )


def discover_topics(cfg: Config, n: int = 5, avoid: list[str] | None = None) -> list[str]:
    """Returneaza o lista de subiecte concrete si actuale, fara cele din `avoid`."""
    client = Anthropic()
    log.info("Caut subiecte de actualitate pe web...")
    final = run_message(
        client,
        tools=[WEB_SEARCH_TOOL],  # descoperirea are nevoie de web search
        model=cfg.model,
        max_tokens=4000,
        thinking={"type": "adaptive"},
        output_config={"effort": cfg.effort},
        messages=[{"role": "user", "content": _prompt(cfg, n, avoid)}],
    )
    data = extract_json(collect_text(final))
    avoid_set = set(avoid or [])
    topics = [t.strip() for t in data.get("topics", []) if t.strip() and t.strip() not in avoid_set]
    log.info("Subiecte gasite: %s", topics)
    return topics


def discover_topic(cfg: Config, avoid: list[str] | None = None) -> str | None:
    """Alege un singur subiect de actualitate (primul gasit), sau None."""
    topics = discover_topics(cfg, n=5, avoid=avoid)
    return topics[0] if topics else None
