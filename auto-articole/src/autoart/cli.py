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
from .autopilot import run_once
from .config import load_config
from .models import STATUS_APPROVED, Draft
from .scheduler import run_batch
from .service import create_draft, publish_draft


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
    draft = create_draft(cfg, topic=args.topic)
    print("\nGata. Draft creat:\n")
    _print_draft(draft)
    print(f"\nRevizuieste cu:  autoart show {draft.id}")
    print(f"Aproba cu:       autoart approve {draft.id}")
    return 0


def cmd_batch(args) -> int:
    cfg = load_config(args.config)
    drafts = run_batch(cfg)
    print(f"\nGenerate {len(drafts)} draft-uri:")
    for d in drafts:
        _print_draft(d)
    return 0


def cmd_auto(args) -> int:
    cfg = load_config(args.config)
    print("Pilot automat: caut un subiect de actualitate, scriu articolul...")
    if args.publish:
        print("  (voi incerca sa si postez automat)")
    draft = run_once(cfg, publish=args.publish)
    print()
    _print_draft(draft)
    if draft.published:
        for name, res in draft.published.items():
            marker = "OK" if res.get("ok") else "ESUAT"
            print(f"[{name}] {marker}: {res.get('detail', '')}")
    elif not args.publish:
        print(f"\nAproba si publica din dashboard sau: autoart approve {draft.id}")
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
    ok = publish_draft(cfg, draft, platforms)
    for name, res in draft.published.items():
        marker = "OK" if res.get("ok") else "ESUAT"
        print(f"[{name}] {marker}: {res.get('detail', '')}")
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="autoart", description=__doc__)
    p.add_argument("--config", default=None, help="Cale catre config.yaml")
    sub = p.add_subparsers(dest="command", required=True)

    g = sub.add_parser("generate", help="Genereaza un draft nou")
    g.add_argument("--topic", default=None, help="Subiect/tema (altfel se alege din config)")
    g.set_defaults(func=cmd_generate)

    sub.add_parser("batch", help="Genereaza mai multe draft-uri (pentru cron)").set_defaults(
        func=cmd_batch
    )

    au = sub.add_parser("auto", help="Pilot automat: gaseste subiect, scrie (si optional posteaza)")
    au.add_argument("--publish", action="store_true", help="Posteaza automat dupa scriere")
    au.set_defaults(func=cmd_auto)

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
