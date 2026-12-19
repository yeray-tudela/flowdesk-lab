"""
FlowDesk - plataforma de gestion de tareas de equipo.

================================= AVISO =================================
Aplicacion DELIBERADAMENTE insegura. Laboratorio de practica de pentesting
para ejecutarse EN LOCAL / entorno controlado y aislado. Prohibido exponerla
a Internet o usarla en produccion.

Es una aplicacion ORIGINAL inspirada en el genero de gestores de tareas de
equipo (estilo Asana / Linear / Trello). No reproduce ninguna marca real.

Vulnerabilidad principal: Server-Side Template Injection (SSTI) en la funcion
"Share Card", que renderiza datos de perfil controlados por el usuario con
render_template_string() (motor Jinja2).
========================================================================
"""
from flask import (
    Flask, request, redirect, url_for, session,
    render_template, render_template_string, abort, Response,
)

app = Flask(__name__)
app.secret_key = "flowdesk-prod-session-key-change-me"

APP_NAME = "FlowDesk"
APP_VER = "1.4.2-beta"

# --- almacen en memoria (se reinicia con el contenedor) ---
users = {}
tasks = {}


def seed():
    base = [
        ("dana.reyes",  "Dana Reyes",   "Dana.Reyes2025",  "Product Lead",
         "Coordinando el roadmap del Q1 y la release 1.5."),
        ("m.keller",    "Marco Keller", "keller-internal", "Backend Engineer",
         "Servicio de notificaciones y mensajeria interna."),
        ("l.ferraro",   "Luca Ferraro", "ferraro.2025",    "Frontend Engineer",
         "Rediseno del tablero y la nueva Share Card."),
        ("admin",       "FlowDesk Admin","FlowDeskAdmin!",  "Workspace Owner",
         "Administracion del workspace de FlowDesk."),
    ]
    for uname, display, pw, title, bio in base:
        users[uname] = {
            "username": uname, "display": display, "password": pw,
            "title": title, "bio": bio,
        }
        tasks[uname] = []
    tasks["dana.reyes"] = [
        {"title": "Cerrar roadmap Q1", "body": "Revisar con el equipo de producto.",
         "status": "En curso"},
        {"title": "Preparar demo cliente", "body": "Lunes 10:00.",
         "status": "Pendiente"},
    ]


seed()


def current():
    u = session.get("user")
    return users.get(u) if u else None


# ----------------------------- publico --------------------------------
@app.route("/")
def index():
    if current():
        return redirect(url_for("tasks_view"))
    return render_template("landing.html", app_name=APP_NAME)


@app.route("/about")
def about():
    return render_template("about.html", app_name=APP_NAME, ver=APP_VER)


@app.route("/robots.txt")
def robots():
    body = "User-agent: *\nDisallow: /profile\nDisallow: /card\nDisallow: /api/\n"
    return Response(body, mimetype="text/plain")


@app.route("/favicon.ico")
def favicon():
    # SVG minimalista servido como favicon (evita 404 feos en el navegador)
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
        "<rect width='32' height='32' rx='7' fill='#6366f1'/>"
        "<path d='M9 16l4 4 9-9' stroke='#fff' stroke-width='3' fill='none' "
        "stroke-linecap='round' stroke-linejoin='round'/></svg>"
    )
    return Response(svg, mimetype="image/svg+xml")


# ----------------------------- auth -----------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        uname = (request.form.get("username") or "").strip()
        display = (request.form.get("display") or "").strip()
        pw = request.form.get("password") or ""
        if not uname or not pw:
            error = "Usuario y contrasena son obligatorios."
        elif uname in users:
            error = "Ese usuario ya existe."
        else:
            users[uname] = {"username": uname, "display": display or uname,
                            "password": pw, "title": "Nuevo miembro", "bio": ""}
            tasks[uname] = []
            session["user"] = uname
            return redirect(url_for("tasks_view"))
    return render_template("register.html", error=error, app_name=APP_NAME)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        uname = (request.form.get("username") or "").strip()
        pw = request.form.get("password") or ""
        u = users.get(uname)
        if u and u["password"] == pw:
            session["user"] = uname
            return redirect(url_for("tasks_view"))
        error = "Credenciales invalidas."
    return render_template("login.html", error=error, app_name=APP_NAME)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# ----------------------------- app ------------------------------------
@app.route("/tasks", methods=["GET", "POST"])
def tasks_view():
    u = current()
    if not u:
        return redirect(url_for("login"))
    if request.method == "POST":
        tasks[u["username"]].append({
            "title": request.form.get("title") or "",
            "body": request.form.get("body") or "",
            "status": "Pendiente",
        })
        return redirect(url_for("tasks_view"))
    return render_template("tasks.html", user=u, tasks=tasks[u["username"]],
                           app_name=APP_NAME)


@app.route("/team")
def team():
    u = current()
    if not u:
        return redirect(url_for("login"))
    return render_template("team.html", user=u, members=list(users.values()),
                           app_name=APP_NAME)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    u = current()
    if not u:
        return redirect(url_for("login"))
    saved = False
    if request.method == "POST":
        u["display"] = request.form.get("display") or u["display"]
        u["title"] = request.form.get("title") or ""
        u["bio"] = request.form.get("bio") or ""
        saved = True
    return render_template("profile.html", user=u, saved=saved, app_name=APP_NAME)


# ---------------------------------------------------------------------------
# *** FUNCION VULNERABLE: Share Card (beta) ***
# Construye una plantilla concatenando datos del usuario (display/title/bio)
# y la renderiza en el servidor con render_template_string -> SSTI (Jinja2).
# ---------------------------------------------------------------------------
CARD_TOP = """
<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Share Card - FlowDesk</title>
<style>
 body{margin:0;min-height:100vh;background:radial-gradient(1200px 600px at 20% -10%,#1e293b,#0b1120);
      color:#e2e8f0;font-family:system-ui,sans-serif;display:flex;
      align-items:center;justify-content:center;padding:24px}
 .card{position:relative;background:#111827;border:1px solid #1f2937;
       border-radius:20px;padding:34px 40px;max-width:440px;width:100%;
       box-shadow:0 20px 60px rgba(0,0,0,.5)}
 .brand{font-weight:800;color:#818cf8;letter-spacing:.3px;margin-bottom:18px}
 .badge{position:absolute;top:22px;right:22px;font-size:11px;color:#f59e0b;
        border:1px solid #f59e0b;border-radius:999px;padding:3px 10px}
 .avatar{width:64px;height:64px;border-radius:50%;
         background:linear-gradient(135deg,#6366f1,#22d3ee);
         display:flex;align-items:center;justify-content:center;
         font-size:26px;font-weight:800;color:#0b1120;margin-bottom:14px}
 h1{margin:.1em 0;font-size:26px}
 .role{color:#94a3b8;margin:2px 0 18px}
 .bio{color:#cbd5e1;line-height:1.6}
 a{color:#60a5fa;text-decoration:none}
</style></head><body><div class="card">
<span class="badge">SHARE CARD · BETA</span>
<div class="brand">FlowDesk</div>
<div class="avatar">"""

CARD_AV = "</div>\n<h1>"
CARD_MID_1 = "</h1>\n<p class='role'>"
CARD_MID_2 = "</p>\n<div class='bio'>"
CARD_BOTTOM = """</div>
<p style="margin-top:22px"><a href="/profile">&larr; volver a mi perfil</a></p>
</div></body></html>"""


@app.route("/card")
@app.route("/card/<username>")
def share_card(username=None):
    viewer = current()
    uname = username or (viewer["username"] if viewer else None)
    if not uname or uname not in users:
        abort(404)
    u = users[uname]
    initial = (u["display"] or u["username"])[:1].upper()
    # VULNERABLE: entrada de usuario concatenada dentro de la plantilla server-side
    tpl = (CARD_TOP + initial + CARD_AV + u["display"]
           + CARD_MID_1 + u["title"] + CARD_MID_2 + u["bio"] + CARD_BOTTOM)
    return render_template_string(tpl)


@app.route("/healthz")
def healthz():
    return "ok", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
