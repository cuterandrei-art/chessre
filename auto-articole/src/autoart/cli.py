"""Interfata de linia de comanda.

Comenzi:
  generate [--topic "..."]     Genereaza un draft nou (+ card de imagine).
  list                         Listeaza draft-urile.
  show <id>                    Afiseaza un draft complet.
  approve <id>                 Aproba un draft pentru publicare.
  reject <id>                  Respinge un draft.
  publish <id> [--platforms a,b]   Publica un draft APROBAT.

Fluxul recomandat:  generate -> show -> approve -> publish
"""
from __future__ import annotations

import argparse
import sys

from . import review, storage
from .config import load_config
from .generator import generate
from .imagegen import render_card
from .models import STATUS_APPROVED, Draft
from .publishers import get_publisher


def _print_draft(draft: Draft, full: bool = False) -> None:
    print(f"[{draft.id}] {draft.status.upper()}  —  {draft.topic}")
    for lang, art in draft.articles.items():
        print(f"  ({lang}) {art.title}")
        if full:
            print(f"      {art.summary}")
            print()
            print(art.body)
            if art.sources:
                print("\n  Surse:")
                for s in art.sources:
                    print(f"    - {s}")
            print(f"\n  Hashtags: {' '.join(art.hashtags)}")
            print("  " + "-" * 60)
    if draft.image_path:
        print(f"  Imagine: {draft.image_path}")
    if draft.published:
        print(f"  Publicat: {draft.published}")


def cmd_generate(args) -> int:
    cfg = load_config(args.config)
    print("Generez articolul... (poate dura, mai ales cu web search)")
    draft = generate(cfg, topic=args.topic)
    # Cardul de imagine pentru prima limba configurata.
    lang = cfg.languages[0] if cfg.languages else next(iter(draft.articles))
    art = draft.articles.get(lang) or next(iter(draft.articles.values()))
    draft.image_path = str(render_card(cfg, art, draft.id))
    storage.save(draft)
    print("\nGata. Draft creat:\n")
    _print_draft(draft)
    print(f"\nRevizuieste cu:  python -m autoart.cli show {draft.id}")
    print(f"Aproba cu:       python -m autoart.cli approve {draft.id}")
    return 0


def cmd_list(args) -> int:
    drafts = storage.list_drafts()
    if not drafts:
        print("Nu exista draft-uri inca. Ruleaza: python -m autoart.cli generate")
        return 0
    for d in drafts:
        _print_draft(d)
    return 0


def cmd_show(args) -> int:
    _print_draft(storage.load(args.id), full=True)
    return 0


def cmd_approve(args) -> int:
    d = review.approve(args.id)
    print(f"Draft {d.id} APROBAT. Publica cu: python -m autoart.cli publish {d.id}")
    return 0


def cmd_reject(args) -> int:
    d = review.reject(args.id)
    print(f"Draft {d.id} respins.")
    return 0


def cmd_publish(args) -> int:
    cfg = load_config(args.config)
    draft = storage.load(args.id)

    if cfg.require_approval and draft.status != STATUS_APPROVED:
        print(
            f"REFUZ: draft {draft.id} nu e aprobat (status: {draft.status}).\n"
            f"Aproba-l intai: python -m autoart.cli approve {draft.id}",
            file=sys.stderr,
        )
        return 1

    platforms = args.platforms.split(",") if args.platforms else cfg.platforms
    any_fail = False
    for name in platforms:
        name = name.strip()
        try:
            result = get_publisher(name).publish(cfg, draft)
        except Exception as exc:  # noqa: BLE001 - raportam clar per platforma
            result_ok, detail = False, str(exc)
            draft.published[name] = {"ok": False, "detail": detail}
            any_fail = True
            print(f"[{name}] EROARE: {detail}")
            continue
        draft.published[name] = {"ok": result.ok, "detail": result.detail, "data": result.data}
        any_fail = any_fail or not result.ok
        marker = "OK" if result.ok else "ESUAT"
        print(f"[{name}] {marker}: {result.detail}")

    if not any_fail:
        draft.status = "published"
    storage.save(draft)
    return 1 if any_fail else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="autoart", description=__doc__)
    p.add_argument("--config", default=None, help="Cale catre config.yaml")
    sub = p.add_subparsers(dest="command", required=True)

    g = sub.add_parser("generate", help="Genereaza un draft nou")
    g.add_argument("--topic", default=None, help="Subiect/tema (altfel se alege din config)")
    g.set_defaults(func=cmd_generate)

    sub.add_parser("list", help="Listeaza draft-urile").set_defaults(func=cmd_list)

    s = sub.add_parser("show", help="Afiseaza un draft")
    s.add_argument("id")
    s.set_defaults(func=cmd_show)

    a = sub.add_parser("approve", help="Aproba un draft")
    a.add_argument("id")
    a.set_defaults(func=cmd_approve)

    r = sub.add_parser("reject", help="Respinge un draft")
    r.add_argument("id")
    r.set_defaults(func=cmd_reject)

    pub = sub.add_parser("publish", help="Publica un draft aprobat")
    pub.add_argument("id")
    pub.add_argument("--platforms", default=None, help="Lista separata prin virgula")
    pub.set_defaults(func=cmd_publish)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
