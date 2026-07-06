"""Gazduirea imaginilor la un URL public (necesar pentru Instagram).

Instagram Graph API nu accepta upload de fisier - are nevoie de un URL public.
Acest modul urca imaginea generata local si returneaza URL-ul ei.

Provideri:
  local -> nu urca; construieste URL din PUBLIC_IMAGE_BASE_URL (gazduire manuala)
  imgbb -> gazduire gratuita (are nevoie de IMGBB_API_KEY)
  s3    -> bucket S3 public (are nevoie de boto3 + credentiale AWS + S3_BUCKET)
"""
from __future__ import annotations

import base64
import os
from pathlib import Path

import requests

from .config import Config
from .log import get_logger

log = get_logger(__name__)


class ImageHostError(RuntimeError):
    pass


def _local(cfg: Config, path: Path) -> str:
    base = os.environ.get("PUBLIC_IMAGE_BASE_URL", "").rstrip("/")
    if not base:
        raise ImageHostError(
            "provider 'local' cere PUBLIC_IMAGE_BASE_URL in .env "
            "(adresa publica unde ai urcat imaginea)."
        )
    return f"{base}/{path.name}"


def _imgbb(cfg: Config, path: Path) -> str:
    key = os.environ.get("IMGBB_API_KEY")
    if not key:
        raise ImageHostError("provider 'imgbb' cere IMGBB_API_KEY in .env.")
    payload = base64.b64encode(path.read_bytes()).decode()
    resp = requests.post(
        "https://api.imgbb.com/1/upload",
        data={"key": key, "image": payload, "name": path.stem},
        timeout=90,
    )
    if not resp.ok:
        raise ImageHostError(f"upload imgbb esuat: {resp.text}")
    url = resp.json().get("data", {}).get("url")
    if not url:
        raise ImageHostError(f"raspuns imgbb neasteptat: {resp.text}")
    return url


def _s3(cfg: Config, path: Path) -> str:
    try:
        import boto3  # import lenes; e dependinta optionala (extras 's3')
    except ImportError as exc:  # pragma: no cover
        raise ImageHostError("provider 's3' cere boto3 (pip install 'auto-articole[s3]').") from exc

    bucket = os.environ.get("S3_BUCKET")
    if not bucket:
        raise ImageHostError("provider 's3' cere S3_BUCKET in .env.")
    region = os.environ.get("AWS_REGION", "eu-central-1")
    key = f"auto-articole/{path.name}"
    s3 = boto3.client("s3", region_name=region)
    s3.upload_file(
        str(path), bucket, key,
        ExtraArgs={"ContentType": "image/png", "ACL": "public-read"},
    )
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"


_PROVIDERS = {"local": _local, "imgbb": _imgbb, "s3": _s3}


def upload(cfg: Config, image_path: str | Path) -> str:
    """Urca imaginea conform providerului din config si returneaza URL-ul public."""
    path = Path(image_path)
    if not path.exists():
        raise ImageHostError(f"nu exista fisierul imagine: {path}")
    provider = cfg.image_host_name
    if provider not in _PROVIDERS:
        raise ImageHostError(f"provider necunoscut de gazduire: {provider!r}")
    log.info("Urc imaginea prin provider '%s'", provider)
    url = _PROVIDERS[provider](cfg, path)
    log.info("URL public imagine: %s", url)
    return url
