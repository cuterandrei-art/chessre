"""Generarea articolelor cu Claude (Anthropic SDK).

Foloseste modelul configurat (implicit claude-opus-4-8) cu:
  - gandire adaptiva (thinking adaptive),
  - streaming (articolele sunt output lung),
  - optional web search server-side pentru ancorare in actualitate.
"""
from __future__ import annotations

import json
import random
import re

from anthropic import Anthropic

from .config import Config
from .models import Article, Draft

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


def _extract_json(text: str) -> dict:
    """Extrage obiectul JSON din raspuns (fie in bloc ```json, fie brut)."""
    match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    candidate = match.group(1) if match else text
    # Fallback: primul { pana la ultimul }.
    if not match:
        start, end = candidate.find("{"), candidate.rfind("}")
        if start != -1 and end != -1:
            candidate = candidate[start : end + 1]
    return json.loads(candidate)


def _collect_text(message) -> str:
    """Concateneaza blocurile de tip text dintr-un mesaj Anthropic."""
    parts = []
    for block in message.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    return "\n".join(parts)


def generate(
    cfg: Config, topic: str | None = None, avoid: list[str] | None = None
) -> Draft:
    """Genereaza un draft pentru un subiect (ales aleator din config daca lipseste).

    `avoid` = lista de subiecte/titluri recente pe care modelul sa nu le reia.
    """
    client = Anthropic()  # citeste ANTHROPIC_API_KEY din mediu
    chosen = topic or (random.choice(cfg.topics) if cfg.topics else "Relatii internationale")

    tools = []
    if cfg.use_web_search:
        tools = [{"type": "web_search_20260209", "name": "web_search"}]

    messages = [{"role": "user", "content": _user_prompt(cfg, chosen, avoid)}]

    # Bucla pentru server-tools: la stop_reason == pause_turn se reia.
    final_message = None
    for _ in range(6):
        kwargs = dict(
            model=cfg.model,
            max_tokens=16000,
            thinking={"type": "adaptive"},
            output_config={"effort": cfg.effort},
            system=_system_prompt(cfg),
            messages=messages,
        )
        if tools:
            kwargs["tools"] = tools

        with client.messages.stream(**kwargs) as stream:
            final_message = stream.get_final_message()

        if final_message.stop_reason == "refusal":
            raise RuntimeError(
                "Cererea a fost refuzata de clasificatoarele de siguranta. "
                "Reformuleaza subiectul."
            )
        if final_message.stop_reason == "pause_turn":
            # Reia turul: readauga mesajul asistentului si continua.
            messages.append({"role": "assistant", "content": final_message.content})
            continue
        break

    if final_message is None:
        raise RuntimeError("Nu s-a primit niciun raspuns de la model.")

    data = _extract_json(_collect_text(final_message))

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
