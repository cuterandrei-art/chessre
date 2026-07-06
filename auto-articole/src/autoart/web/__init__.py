"""Panou web de aprobare (mobil-friendly).

Ruleaza:  autoart-web   sau   python -m autoart.web
Permite: vezi draft-urile, citesti articolul + imaginea, aprobi/respingi/publici.
"""
from __future__ import annotations

import os
import secrets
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

from .. import review, storage
from ..config import ROOT, load_config
from ..models import STATUS_APPROVED
from ..service import publish_draft

BASE = """
<!doctype html><html lang="ro"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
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
input{padding:10px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#fff}
</style></head><body>
<header>📰 auto-articole {% if session.get('auth') %}· <a href="{{url_for('logout')}}">iesire</a>{% endif %}</header>
<main>{{ body|safe }}</main></body></html>
"""

LIST = """
{% if not drafts %}<p class="muted">Niciun draft. Genereaza cu <code>autoart generate</code>.</p>{% endif %}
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
    {% if d.status != 'approved' %}<button class="b-approve" formaction="{{url_for('do_approve', draft_id=d.id)}}">✔ Aproba</button>{% endif %}
    <button class="b-reject" formaction="{{url_for('do_reject', draft_id=d.id)}}">✖ Respinge</button>
    {% if d.status == 'approved' %}<button class="b-publish" formaction="{{url_for('do_publish', draft_id=d.id)}}">▲ Publica</button>{% endif %}
  </form>
</div>
"""

LOGIN = """
<div class="card"><form method="post">
  <p>Parola:</p><input type="password" name="password" autofocus>
  <button class="b-publish">Intra</button>
</form></div>
"""


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ.get("DASHBOARD_SECRET", secrets.token_hex(16))
    cfg = load_config()
    password = os.environ.get("DASHBOARD_PASSWORD", "")

    def render(body: str, **ctx) -> str:
        inner = render_template_string(body, **ctx)
        return render_template_string(BASE, body=inner)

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
        return render(LIST, drafts=storage.list_drafts())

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
    app.run(host=host, port=port)


if __name__ == "__main__":
    main()
