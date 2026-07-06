"""Panou web de aprobare (mobil-friendly).

Ruleaza:  autoart-web   sau   python -m autoart.web
Permite: vezi draft-urile, citesti articolul + imaginea, aprobi/respingi/publici.
"""
from __future__ import annotations

import os
import secrets
import threading
from functools import wraps

from flask import (
    Flask,
    abort,
    redirect,
    render_template_string,
    request,
    send_file,
    session,
    url_for,
)

import webbrowser

from .. import review, settings, storage
from ..config import ROOT, load_config
from ..imagegen import render_card
from ..log import get_logger
from ..models import STATUS_APPROVED, STATUS_DRAFT
from ..service import create_draft, publish_draft

log = get_logger(__name__)

# Stare pentru generarea in fundal (butonul din dashboard nu blocheaza pagina).
_jobs = {"running": 0, "errors": []}
_lock = threading.Lock()


def _run_generate(cfg, topic: str) -> None:
    try:
        create_draft(cfg, topic=topic or None)
    except Exception as exc:  # noqa: BLE001
        log.error("Generare esuata: %s", exc)
        with _lock:
            _jobs["errors"].append(str(exc))
    finally:
        with _lock:
            _jobs["running"] -= 1


def _run_auto(cfg) -> None:
    """Pilot automat din dashboard: gaseste subiect + scrie (fara postare)."""
    from ..autopilot import run_once
    try:
        run_once(cfg, publish=False)
    except Exception as exc:  # noqa: BLE001
        log.error("Pilot automat esuat: %s", exc)
        with _lock:
            _jobs["errors"].append(str(exc))
    finally:
        with _lock:
            _jobs["running"] -= 1

BASE = """
<!doctype html><html lang="ro"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{% if refresh %}<meta http-equiv="refresh" content="6">{% endif %}
<title>auto-articole</title>
<style>
:root{color-scheme:dark}
body{font-family:system-ui,-apple-system,sans-serif;margin:0;background:#0f172a;color:#f8fafc}
header{padding:16px 20px;background:#1e293b;position:sticky;top:0;font-weight:700}
main{padding:16px 20px;max-width:760px;margin:0 auto}
a{color:#38bdf8;text-decoration:none}
.card{background:#1e293b;border-radius:12px;padding:16px;margin:12px 0}
.badge{font-size:12px;padding:3px 9px;border-radius:99px;background:#334155}
.badge.approved{background:#065f46}.badge.published{background:#1d4ed8}
.badge.rejected{background:#7f1d1d}.badge.draft{background:#475569}
.title{font-size:18px;font-weight:700;margin:6px 0}
.muted{color:#94a3b8;font-size:14px}
img{max-width:100%;border-radius:10px;margin:12px 0}
button{font-size:15px;padding:10px 16px;border:0;border-radius:10px;color:#fff;cursor:pointer;margin:4px 4px 0 0}
.b-approve{background:#059669}.b-reject{background:#b91c1c}.b-publish{background:#2563eb}
pre{white-space:pre-wrap;word-wrap:break-word;line-height:1.5;font-family:inherit}
input,textarea{padding:10px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#fff;font-family:inherit;font-size:14px}
label{display:block;margin-top:10px}
</style></head><body>
<header>📰 <a href="{{url_for('index')}}" style="color:#f8fafc">auto-articole</a>
 · <a href="{{url_for('settings_page')}}">⚙ Setari</a>
 {% if session.get('auth') %}· <a href="{{url_for('logout')}}">iesire</a>{% endif %}</header>
<main>{{ body|safe }}</main></body></html>
"""

LIST = """
{% if not has_key %}
<div class="card" style="border:1px solid #f59e0b">
  ⚠ Nu ai pus inca <b>cheia Anthropic</b>. Fara ea nu se pot scrie articole.
  <div style="margin-top:8px"><a href="{{url_for('settings_page')}}"><button type="button" class="b-publish">⚙ Adauga cheia (Setari)</button></a></div>
</div>
{% endif %}
<div class="card">
  <form method="post" action="{{url_for('do_generate')}}">
    <div class="title">➕ Articol nou</div>
    <input name="topic" placeholder="Subiect (optional — altfel alege singur)"
           style="width:100%;box-sizing:border-box;margin:8px 0">
    <button class="b-publish">Genereaza</button>
  </form>
  <form method="post" action="{{url_for('do_auto')}}" style="margin-top:10px">
    <button class="b-approve">🔎 Gaseste subiect de actualitate + scrie</button>
  </form>
</div>
{% if generating %}<div class="card">⏳ Se genereaza un articol... pagina se reincarca singura.</div>{% endif %}
{% for e in errors %}<div class="card" style="border:1px solid #b91c1c">⚠ Eroare: {{e}}</div>{% endfor %}
{% if not drafts %}<p class="muted">Niciun draft inca. Apasa „Genereaza" mai sus.</p>{% endif %}
{% for d in drafts %}
<div class="card">
  <span class="badge {{d.status}}">{{d.status}}</span>
  <div class="title"><a href="{{url_for('detail', draft_id=d.id)}}">{{d.topic}}</a></div>
  {% for lang, art in d.articles.items() %}<div class="muted">({{lang}}) {{art.title}}</div>{% endfor %}
</div>
{% endfor %}
"""

DETAIL = """
<p><a href="{{url_for('index')}}">← toate</a></p>
<div class="card">
  <span class="badge {{d.status}}">{{d.status}}</span>
  <div class="title">{{d.topic}}</div>
  {% if d.image_path %}<img src="{{url_for('image', draft_id=d.id)}}" alt="card">{% endif %}
  {% for lang, art in d.articles.items() %}
    <h3>({{lang}}) {{art.title}}</h3>
    <p class="muted">{{art.summary}}</p>
    <pre>{{art.body}}</pre>
    {% if art.sources %}<p class="muted">Surse: {% for s in art.sources %}<a href="{{s}}">{{s}}</a> {% endfor %}</p>{% endif %}
    <p class="muted">{{art.hashtags|join(' ')}}</p>
  {% endfor %}
  {% if d.published %}<p class="muted">Rezultat publicare: {{d.published}}</p>{% endif %}
  <form method="post" style="margin-top:12px">
    <a href="{{url_for('edit', draft_id=d.id)}}"><button type="button" style="background:#475569">✎ Editeaza</button></a>
    {% if d.status != 'approved' %}<button class="b-approve" formaction="{{url_for('do_approve', draft_id=d.id)}}">✔ Aproba</button>{% endif %}
    <button class="b-reject" formaction="{{url_for('do_reject', draft_id=d.id)}}">✖ Respinge</button>
    {% if d.status == 'approved' %}<button class="b-publish" formaction="{{url_for('do_publish', draft_id=d.id)}}">▲ Publica</button>{% endif %}
  </form>
</div>
"""

EDIT = """
<p><a href="{{url_for('detail', draft_id=d.id)}}">← inapoi</a></p>
<div class="card">
  <div class="title">✎ Editeaza: {{d.topic}}</div>
  <p class="muted">Dupa salvare, articolul revine la stadiul „draft" si trebuie aprobat din nou.</p>
  <form method="post">
  {% for lang, art in d.articles.items() %}
    <h3>({{lang}})</h3>
    <label class="muted">Titlu</label>
    <input name="title_{{lang}}" value="{{art.title}}" style="width:100%;box-sizing:border-box">
    <label class="muted">Rezumat</label>
    <textarea name="summary_{{lang}}" rows="2" style="width:100%;box-sizing:border-box">{{art.summary}}</textarea>
    <label class="muted">Corp</label>
    <textarea name="body_{{lang}}" rows="14" style="width:100%;box-sizing:border-box">{{art.body}}</textarea>
    <label class="muted">Hashtags (separate prin spatiu)</label>
    <input name="hashtags_{{lang}}" value="{{art.hashtags|join(' ')}}" style="width:100%;box-sizing:border-box">
    <label class="muted">Text pe imagine</label>
    <input name="caption_{{lang}}" value="{{art.image_caption}}" style="width:100%;box-sizing:border-box">
  {% endfor %}
    <button class="b-approve" style="margin-top:14px">💾 Salveaza</button>
  </form>
</div>
"""

LOGIN = """
<div class="card"><form method="post">
  <p>Parola:</p><input type="password" name="password" autofocus>
  <button class="b-publish">Intra</button>
</form></div>
"""

SETTINGS = """
<p><a href="{{url_for('index')}}">← inapoi</a></p>
<div class="card">
  <div class="title">⚙ Setari — chei</div>
  <p class="muted">Lipeste cheile aici. Se salveaza automat pe calculatorul tau
  (fisierul .env). Lasa gol un camp ca sa nu-l schimbi.</p>
  {% if saved %}<p style="color:#34d399">✔ Salvat!</p>{% endif %}
  <form method="post">
  {% for f in fields %}
    <label>{{f.label}}
      {% if current.get(f.key) %}<span class="muted">— acum: {{ mask(current[f.key]) }}</span>
      {% else %}<span class="muted">— nesetat</span>{% endif %}
    </label>
    <input name="{{f.key}}" placeholder="lipeste aici (sau lasa gol)"
           style="width:100%;box-sizing:border-box">
    <div class="muted" style="margin:2px 0 12px">{{f.help}}</div>
  {% endfor %}
    <button class="b-approve">💾 Salveaza</button>
  </form>
</div>
"""


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ.get("DASHBOARD_SECRET", secrets.token_hex(16))
    cfg = load_config()
    password = os.environ.get("DASHBOARD_PASSWORD", "")

    def render(body: str, refresh: bool = False, **ctx) -> str:
        inner = render_template_string(body, **ctx)
        return render_template_string(BASE, body=inner, refresh=refresh)

    def protected(fn):
        @wraps(fn)
        def wrapper(*a, **k):
            if password and not session.get("auth"):
                return redirect(url_for("login"))
            return fn(*a, **k)
        return wrapper

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if request.form.get("password") == password:
                session["auth"] = True
                return redirect(url_for("index"))
        return render(LOGIN)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    @protected
    def index():
        with _lock:
            generating = _jobs["running"] > 0
            errors = list(_jobs["errors"])
            _jobs["errors"].clear()
        return render(
            LIST,
            refresh=generating,
            drafts=storage.list_drafts(),
            generating=generating,
            errors=errors,
            has_key=bool(os.environ.get("ANTHROPIC_API_KEY")),
        )

    @app.route("/settings", methods=["GET", "POST"])
    @protected
    def settings_page():
        saved = False
        if request.method == "POST":
            updates = {
                f["key"]: request.form.get(f["key"], "").strip()
                for f in settings.FIELDS
                if request.form.get(f["key"], "").strip()
            }
            if updates:
                settings.set_env(updates)
                saved = True
        return render(
            SETTINGS,
            fields=settings.FIELDS,
            current=settings.read_env(),
            mask=settings.mask,
            saved=saved,
        )

    @app.route("/generate", methods=["POST"])
    @protected
    def do_generate():
        topic = request.form.get("topic", "").strip()
        with _lock:
            _jobs["running"] += 1
        threading.Thread(target=_run_generate, args=(cfg, topic), daemon=True).start()
        return redirect(url_for("index"))

    @app.route("/auto", methods=["POST"])
    @protected
    def do_auto():
        with _lock:
            _jobs["running"] += 1
        threading.Thread(target=_run_auto, args=(cfg,), daemon=True).start()
        return redirect(url_for("index"))

    @app.route("/d/<draft_id>")
    @protected
    def detail(draft_id):
        return render(DETAIL, d=storage.load(draft_id))

    @app.route("/d/<draft_id>/image")
    @protected
    def image(draft_id):
        d = storage.load(draft_id)
        if not d.image_path or not os.path.exists(d.image_path):
            abort(404)
        return send_file(d.image_path)

    @app.route("/d/<draft_id>/edit", methods=["GET", "POST"])
    @protected
    def edit(draft_id):
        d = storage.load(draft_id)
        if request.method == "POST":
            for lang, art in d.articles.items():
                art.title = request.form.get(f"title_{lang}", art.title).strip()
                art.summary = request.form.get(f"summary_{lang}", art.summary).strip()
                art.body = request.form.get(f"body_{lang}", art.body).strip()
                art.hashtags = request.form.get(f"hashtags_{lang}", "").split()
                art.image_caption = request.form.get(
                    f"caption_{lang}", art.image_caption
                ).strip()
            # Regenereaza cardul de imagine (titlul/captionul s-au putut schimba).
            lang0 = cfg.languages[0] if cfg.languages else next(iter(d.articles))
            art0 = d.articles.get(lang0) or next(iter(d.articles.values()))
            d.image_path = str(render_card(cfg, art0, d.id))
            # Modificarea reseteaza aprobarea: trebuie reaprobat.
            d.status = STATUS_DRAFT
            storage.save(d)
            return redirect(url_for("detail", draft_id=draft_id))
        return render(EDIT, d=d)

    @app.route("/d/<draft_id>/approve", methods=["POST"])
    @protected
    def do_approve(draft_id):
        review.approve(draft_id)
        return redirect(url_for("detail", draft_id=draft_id))

    @app.route("/d/<draft_id>/reject", methods=["POST"])
    @protected
    def do_reject(draft_id):
        review.reject(draft_id)
        return redirect(url_for("detail", draft_id=draft_id))

    @app.route("/d/<draft_id>/publish", methods=["POST"])
    @protected
    def do_publish(draft_id):
        d = storage.load(draft_id)
        if cfg.require_approval and d.status != STATUS_APPROVED:
            abort(403, "draft neaprobat")
        publish_draft(cfg, d)
        return redirect(url_for("detail", draft_id=draft_id))

    return app


def main() -> None:
    cfg = load_config()
    app = create_app()
    host = cfg.dashboard.get("host", "127.0.0.1")
    port = int(cfg.dashboard.get("port", 8000))
    url = f"http://localhost:{port}"
    print(f"\n  Panoul ruleaza la:  {url}")
    print("  Se deschide automat in browser. Opreste cu Ctrl+C.\n")
    # Deschide browserul automat (dezactiveaza cu AUTOART_NO_BROWSER=1).
    if not os.environ.get("AUTOART_NO_BROWSER"):
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host=host, port=port, threaded=True)


if __name__ == "__main__":
    main()
