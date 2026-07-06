"""Teste pentru parsarea raspunsului (fara apel real la API)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from autoart.generator import _extract_json


def test_extract_json_from_fenced_block():
    text = 'Ceva text\n```json\n{"topic": "X", "articles": {}}\n```\ncoada'
    data = _extract_json(text)
    assert data["topic"] == "X"


def test_extract_json_raw():
    text = '{"topic": "Y", "articles": {"ro": {"title": "T"}}}'
    data = _extract_json(text)
    assert data["articles"]["ro"]["title"] == "T"
