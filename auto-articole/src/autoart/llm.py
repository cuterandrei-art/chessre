"""Ajutoare comune pentru apelurile la Claude (Anthropic SDK)."""
from __future__ import annotations

import json
import re

WEB_SEARCH_TOOL = {"type": "web_search_20260209", "name": "web_search"}


def collect_text(message) -> str:
    """Concateneaza blocurile de tip text dintr-un mesaj Anthropic."""
    return "\n".join(
        b.text for b in message.content if getattr(b, "type", None) == "text"
    )


def extract_json(text: str) -> dict:
    """Extrage obiectul JSON din raspuns (bloc ```json sau brut)."""
    match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    candidate = match.group(1) if match else text
    if not match:
        start, end = candidate.find("{"), candidate.rfind("}")
        if start != -1 and end != -1:
            candidate = candidate[start : end + 1]
    return json.loads(candidate)


def run_message(client, *, tools=None, **kwargs):
    """Apel streaming cu gestionarea server-tools (pause_turn) si a refuzurilor.

    Returneaza mesajul final. Ridica RuntimeError la refuz de siguranta.
    """
    messages = list(kwargs.pop("messages"))
    final = None
    for _ in range(6):
        call = dict(kwargs)
        call["messages"] = messages
        if tools:
            call["tools"] = tools
        with client.messages.stream(**call) as stream:
            final = stream.get_final_message()

        if final.stop_reason == "refusal":
            raise RuntimeError(
                "Cererea a fost refuzata de clasificatoarele de siguranta. "
                "Reformuleaza subiectul."
            )
        if final.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": final.content})
            continue
        break

    if final is None:
        raise RuntimeError("Nu s-a primit niciun raspuns de la model.")
    return final
