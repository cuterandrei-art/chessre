"""Generarea articolelor cu Claude (Anthropic SDK).

Foloseste modelul configurat (implicit claude-opus-4-8) cu:
  - gandire adaptiva (thinking adaptive),
  - streaming (articolele sunt output lung),
  - optional web search server-side pentru ancorare in actualitate.
"""
from __future__ import annotations

import random

from anthropic import Anthropic

from .config import Config
from .llm import WEB_SEARCH_TOOL, collect_text, extract_json, run_message
from .models import Article, Draft

# Alias pastrat pentru compatibilitate (folosit in teste).
_extract_json = extract_json

LANG_NAMES = {"ro": "romana", "en": "engleza"}


def _system_prompt(cfg: Config) -> str:
    langs = ", ".join(LANG_NAMES.get(l, l) for l in cfg.languages)
    return (
        "Esti un jurnalist si analist specializat in politica si relatii "
        "internationale, care scrie articole pentru Patreon si Instagram.\n\n"
        f"Ton editorial: {cfg.editorial_voice.strip()}\n\n"
        f"Scrie articolul in fiecare dintre aceste limbi: {langs}. "
        f"Tinteste ~{cfg.target_words} de cuvinte pe limba.\n\n"
        "Reguli importante:\n"
        "- Fii factual. Daca ai cautat surse, citeaza-le si nu inventa cifre.\n"
        "- Cand un subiect e disputat, prezinta echilibrat mai multe perspective.\n"
        "- Marcheaza clar analiza/opinia fata de fapte.\n"
        "- Hashtag-urile: relevante, fara spam, potrivite pentru Instagram.\n"
    )


def _user_prompt(cfg: Config, topic: str, avoid: list[str] | None = None) -> str:
    lang_keys = ", ".join(f'"{l}"' for l in cfg.languages)
    avoid_block = ""
    if avoid:
        joined = "\n".join(f"- {a}" for a in avoid)
        avoid_block = (
            "\nEVITA sa reiei aceste subiecte/titluri recente (alege altceva):\n"
            f"{joined}\n"
        )
    return (
        f"Alege un subiect concret si de actualitate din tema: {topic}.\n"
        f"{avoid_block}"
        "Scrie un articol complet despre el.\n\n"
        "Raspunde EXCLUSIV cu un singur bloc de cod JSON (```json ... ```), "
        "cu structura:\n"
        "{\n"
        f'  "topic": "subiectul concret ales",\n'
        f'  "articles": {{\n'
        f"    // cate o intrare pentru fiecare cod de limba: {lang_keys}\n"
        '    "<lang>": {\n'
        '      "title": "titlu",\n'
        '      "body": "corpul articolului (poate contine paragrafe separate prin \\n\\n)",\n'
        '      "summary": "rezumat de 1-2 fraze",\n'
        '      "hashtags": ["#tag1", "#tag2"],\n'
        '      "image_caption": "text scurt pentru cardul de imagine (max ~120 caractere)",\n'
        '      "sources": ["url1", "url2"]\n'
        "    }\n"
        "  }\n"
        "}\n"
        "Nu adauga text in afara blocului JSON."
    )


def generate(
    cfg: Config, topic: str | None = None, avoid: list[str] | None = None
) -> Draft:
    """Genereaza un draft pentru un subiect (ales aleator din config daca lipseste).

    `avoid` = lista de subiecte/titluri recente pe care modelul sa nu le reia.
    """
    client = Anthropic()  # citeste ANTHROPIC_API_KEY din mediu
    chosen = topic or (random.choice(cfg.topics) if cfg.topics else "Relatii internationale")

    tools = [WEB_SEARCH_TOOL] if cfg.use_web_search else None
    final_message = run_message(
        client,
        tools=tools,
        model=cfg.model,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": cfg.effort},
        system=_system_prompt(cfg),
        messages=[{"role": "user", "content": _user_prompt(cfg, chosen, avoid)}],
    )

    data = extract_json(collect_text(final_message))

    articles: dict[str, Article] = {}
    for lang, art in data.get("articles", {}).items():
        articles[lang] = Article(
            language=lang,
            title=art.get("title", "").strip(),
            body=art.get("body", "").strip(),
            summary=art.get("summary", "").strip(),
            hashtags=list(art.get("hashtags", [])),
            image_caption=art.get("image_caption", "").strip(),
            sources=list(art.get("sources", [])),
        )

    if not articles:
        raise RuntimeError("Modelul nu a returnat niciun articol valid.")

    return Draft(topic=data.get("topic", chosen), articles=articles)
