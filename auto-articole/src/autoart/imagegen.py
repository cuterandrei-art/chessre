"""Genereaza un card de imagine pentru Instagram din titlu + caption.

Nu foloseste servicii externe: deseneaza local un card brand cu Pillow.
"""
from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .config import ROOT, Config
from .models import Article

OUT_DIR = ROOT / "out"


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Incearca fonturi DejaVu (uzuale pe Linux), altfel fontul implicit."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(text: str, width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        lines.extend(textwrap.wrap(paragraph, width=width) or [""])
    return lines


def render_card(cfg: Config, article: Article, draft_id: str) -> Path:
    """Deseneaza un card 1080x1350 cu titlul si captionul; returneaza calea PNG."""
    conf = cfg.image or {}
    w = int(conf.get("width", 1080))
    h = int(conf.get("height", 1350))
    bg = conf.get("background", "#0f172a")
    fg = conf.get("foreground", "#f8fafc")
    accent = conf.get("accent", "#38bdf8")

    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)

    margin = 90
    # Bara de accent sus.
    draw.rectangle([margin, margin, margin + 120, margin + 14], fill=accent)

    title_font = _load_font(64, bold=True)
    caption_font = _load_font(38)

    y = margin + 70
    for line in _wrap(article.title, width=22):
        draw.text((margin, y), line, font=title_font, fill=fg)
        y += 78

    y += 30
    caption = article.image_caption or article.summary
    for line in _wrap(caption, width=38):
        draw.text((margin, y), line, font=caption_font, fill=accent)
        y += 52

    # Eticheta cu limba, jos.
    label_font = _load_font(30, bold=True)
    draw.text(
        (margin, h - margin - 30),
        article.language.upper(),
        font=label_font,
        fill=fg,
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{draft_id}_{article.language}.png"
    img.save(path, "PNG")
    return path
