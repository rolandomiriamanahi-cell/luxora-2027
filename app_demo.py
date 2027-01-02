import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Flask, render_template_string, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "renovacion100_clave_segura_2027")

DB_NAME = "renovacion100.db"
UPLOAD_FOLDER = "static/comprobantes"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

TZ_AR = timezone(timedelta(hours=-3))

def ahora_ar():
    return datetime.now(TZ_AR)

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

NIVELES = [
    {"id": 1, "nombre": "Despertar", "precio": 3000, "activos": 0, "dias": 3, "diario": 1500, "total": 4500, "max_compras": 1},
    {"id": 2, "nombre": "Esencial", "precio": 5000, "activos": 1, "dias": 5, "diario": 1600, "total": 8000, "max_compras": 2},
    {"id": 3, "nombre": "Raíz", "precio": 8000, "activos": 2, "dias": 10, "diario": 1100, "total": 11000, "max_compras": 2},
    {"id": 4, "nombre": "Esperanza", "precio": 12000, "activos": 3, "dias": 12, "diario": 1400, "total": 16800, "max_compras": 2},
    {"id": 5, "nombre": "Fuerza", "precio": 18000, "activos": 5, "dias": 15, "diario": 1680, "total": 25200, "max_compras": 2},
    {"id": 6, "nombre": "Impulso", "precio": 25000, "activos": 7, "dias": 18, "diario": 1944, "total": 35000, "max_compras": 3},
    {"id": 7, "nombre": "Crecer", "precio": 35000, "activos": 10, "dias": 20, "diario": 2450, "total": 49000, "max_compras": 3},
    {"id": 8, "nombre": "Evolución", "precio": 50000, "activos": 14, "dias": 25, "diario": 2800, "total": 70000, "max_compras": 3},
    {"id": 9, "nombre": "Expansión", "precio": 75000, "activos": 18, "dias": 30, "diario": 3500, "total": 105000, "max_compras": 3},
    {"id": 10, "nombre": "Plenitud", "precio": 100000, "activos": 25, "dias": 35, "diario": 4000, "total": 140000, "max_compras": 999},
    {"id": 11, "nombre": "Trascendencia", "precio": 150000, "activos": 5, "dias": 40, "diario": 5625, "total": 225000, "max_compras": 999},
    {"id": 12, "nombre": "Legado", "precio": 200000, "activos": 8, "dias": 50, "diario": 6400, "total": 320000, "max_compras": 999},
    {"id": 13, "nombre": "Faro", "precio": 300000, "activos": 10, "dias": 60, "diario": 8500, "total": 510000, "max_compras": 999},
]

PROMOS_ESPECIALES = [
    {"id": 101, "nombre": "Promo Inicial", "precio": 10000, "pago_diario": 3000, "dias": 5, "cupo": 10},
    {"id": 102, "nombre": "Promo Bronce", "precio": 15000, "pago_diario": 4500, "dias": 5, "cupo": 10},
    {"id": 103, "nombre": "Promo Plata", "precio": 30000, "pago_diario": 9000, "dias": 5, "cupo": 999999},
    {"id": 104, "nombre": "Promo Oro", "precio": 50000, "pago_diario": 15000, "dias": 5, "cupo": 999999},
    {"id": 105, "nombre": "Promo Diamante", "precio": 100000, "pago_diario": 30000, "dias": 5, "cupo": 999999},
]
def init_db():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telefono TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        codigo_ref TEXT UNIQUE NOT NULL,
        referido_por INTEGER,
        saldo_retirable REAL DEFAULT 0,
        saldo_reinversion REAL DEFAULT 0,
        es_admin INTEGER DEFAULT 0,
        ultimo_bono_diario TEXT DEFAULT '',
        ultimo_salario TEXT DEFAULT '',
        creado_en TEXT
    );
    CREATE TABLE IF NOT EXISTS inversiones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        plan_id INTEGER,
        nombre TEXT,
        monto REAL,
        diario REAL,
        dias_totales INTEGER,
        dias_pagados INTEGER DEFAULT 0,
        ultimo_pago TEXT,
        activa INTEGER DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS recargas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        monto REAL,
        comprobante TEXT,
        estado TEXT DEFAULT 'pendiente',
        fecha TEXT
    );
    CREATE TABLE IF NOT EXISTS retiros (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        monto_solicitado REAL,
        retencion REAL,
        monto_neto REAL,
        alias_cbu TEXT,
        estado TEXT DEFAULT 'pendiente',
        fecha TEXT
    );
    CREATE TABLE IF NOT EXISTS config_banco (
        id INTEGER PRIMARY KEY,
        alias TEXT,
        cbu TEXT,
        titular TEXT,
        telegram_soporte TEXT
    );
    CREATE TABLE IF NOT EXISTS movimientos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        detalle TEXT,
        monto REAL,
        fecha TEXT
    );
    """)
    cur = db.execute("SELECT COUNT(*) FROM config_banco")
    if cur.fetchone()[0] == 0:
        db.execute("INSERT INTO config_banco VALUES (1, 'renovacion.100.mp', '0000003100000000000000', 'Renovacion Oficial', 'https://t.me')")
    cur_admin = db.execute("SELECT COUNT(*) FROM usuarios WHERE es_admin=1")
    if cur_admin.fetchone()[0] == 0:
        db.execute("INSERT INTO usuarios (telefono, password, codigo_ref, saldo_retirable, es_admin, creado_en) VALUES (?, ?, ?, ?, 1, ?)",
                   ("admin", generate_password_hash("admin1234"), "ADMIN100", 0, ahora_ar().strftime("%Y-%m-%d %H:%M")))
    db.commit()
    db.close()

init_db()
def login_req(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrap

def procesar_automaticos(user_id):
    db = get_db()
    hoy = ahora_ar().strftime("%Y-%m-%d")
    u = db.execute("SELECT * FROM usuarios WHERE id=?", (user_id,)).fetchone()
    if not u:
        db.close()
        return

    invs = db.execute("SELECT * FROM inversiones WHERE usuario_id=? AND activa=1", (user_id,)).fetchall()
    tiene_activa = len(invs) > 0
    for inv in invs:
        if inv["ultimo_pago"] != hoy and inv["dias_pagados"] < inv["dias_totales"]:
            nuevos_dias = inv["dias_pagados"] + 1
            activa = 1 if nuevos_dias < inv["dias_totales"] else 0
            db.execute("UPDATE inversiones SET dias_pagados=?, ultimo_pago=?, activa=? WHERE id=?",
                       (nuevos_dias, hoy, activa, inv["id"]))
            db.execute("UPDATE usuarios SET saldo_retirable = saldo_retirable + ? WHERE id=?", (inv["diario"], user_id))
            db.execute("INSERT INTO movimientos (usuario_id, detalle, monto, fecha) VALUES (?, ?, ?, ?)",
                       (user_id, f"Rendimiento {inv['nombre']} (Día {nuevos_dias}/{inv['dias_totales']})", inv["diario"], ahora_ar().strftime("%Y-%m-%d %H:%M")))

    if tiene_activa and u["ultimo_bono_diario"] != hoy:
        db.execute("UPDATE usuarios SET saldo_reinversion = saldo_reinversion + 200, ultimo_bono_diario=? WHERE id=?", (hoy, user_id))
        db.execute("INSERT INTO movimientos (usuario_id, detalle, monto, fecha) VALUES (?, ?, ?, ?)",
                   (user_id, "Bono diario activo (Reinversión)", 200, ahora_ar().strftime("%Y-%m-%d %H:%M")))

    if ahora_ar().weekday() == 4 and tiene_activa and u["ultimo_salario"] != hoy:
        activos = contar_activos(db, user_id)
        salario = 0
        if activos >= 15: salario = 7500
        elif activos >= 12: salario = 6000
        elif activos >= 9: salario = 4500
        elif activos >= 6: salario = 3000
        elif activos >= 3: salario = 1500
        if salario > 0:
            db.execute("UPDATE usuarios SET saldo_retirable = saldo_retirable + ?, ultimo_salario=? WHERE id=?", (salario, hoy, user_id))
            db.execute("INSERT INTO movimientos (usuario_id, detalle, monto, fecha) VALUES (?, ?, ?, ?)",
                       (user_id, f"Salario Semanal ({activos} activos)", salario, ahora_ar().strftime("%Y-%m-%d %H:%M")))

    db.commit()
    db.close()

def contar_activos(db, user_id):
    refs = db.execute("SELECT id FROM usuarios WHERE referido_por=?", (user_id,)).fetchall()
    activos = 0
    for r in refs:
        c = db.execute("SELECT COUNT(*) FROM inversiones WHERE usuario_id=?", (r["id"],)).fetchone()[0]
        if c > 0:
            activos += 1
    return activos

def volumen_equipo(db, user_id):
    refs = db.execute("SELECT id FROM usuarios WHERE referido_por=?", (user_id,)).fetchall()
    total = 0
    for r in refs:
        s = db.execute("SELECT COALESCE(SUM(monto), 0) FROM inversiones WHERE usuario_id=?", (r["id"],)).fetchone()[0]
        total += s
    return total
BASE_STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  body { background:#0b132b; color:#f8f9fa; font-family:sans-serif; margin:0; padding:12px; }
  .card { background:#1c2541; border:1px solid #3a506b; border-radius:12px; padding:14px; margin-bottom:12px; }
  .btn { background:#10b981; color:#fff; border:none; padding:10px 14px; border-radius:8px; font-weight:bold; width:100%; cursor:pointer; text-decoration:none; display:inline-block; text-align:center; box-sizing:border-box; }
  .btn-gold { background:#d97706; color:#fff; }
  .btn-gray { background:#334155; color:#94a3b8; cursor:not-allowed; }
  .tabs { display:flex; gap:6px; overflow-x:auto; margin-bottom:12px; padding-bottom:4px; }
  .tab { background:#1c2541; color:#cbd5e1; padding:8px 12px; border-radius:8px; text-decoration:none; white-space:nowrap; font-size:14px; border:1px solid #3a506b; }
  .tab.active { background:#10b981; color:#fff; border-color:#10b981; font-weight:bold; }
  input, select { width:100%; padding:10px; margin:6px 0 12px; border-radius:8px; border:1px solid #3a506b; background:#0b132b; color:#fff; box-sizing:border-box; }
  .badge { background:#065f46; color:#6ee7b7; padding:3px 8px; border-radius:6px; font-size:12px; }
  .alert { background:#7f1d1d; color:#fecaca; padding:10px; border-radius:8px; margin-bottom:10px; font-size:14px; }
  .ok { background:#064e3b; color:#a7f3d0; padding:10px; border-radius:8px; margin-bottom:10px; font-size:14px; }
</style>
"""

@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("panel"))
    msg = ""
    if request.method == "POST":
        tel = request.form.get("telefono", "").strip()
        pw = request.form.get("password", "").strip()
        db = get_db()
        u = db.execute("SELECT * FROM usuarios WHERE telefono=?", (tel,)).fetchone()
        db.close()
        if u and check_password_hash(u["password"], pw):
            session["user_id"] = u["id"]
            session["es_admin"] = u["es_admin"]
            return redirect(url_for("panel"))
        msg = "Teléfono o contraseña incorrectos."
    return render_template_string(BASE_STYLE + """
    <div class="card" style="max-width:400px;margin:30px auto;">
      <h2 style="color:#10b981;text-align:center;">RENOVACIÓN 100%</h2>
      {% if msg %}<div class="alert">{{msg}}</div>{% endif %}
      <form method="post">
        <label>Teléfono</label><input name="telefono" required>
        <label>Contraseña</label><input type="password" name="password" required>
        <button class="btn">Ingresar</button>
      </form>
      <p style="text-align:center;margin-top:14px;"><a href="/registro" style="color:#fbbf24;">Crear cuenta nueva</a></p>
    </div>
    """, msg=msg)
@app.route("/registro", methods=["GET", "POST"])
def registro():
    ref_code = request.args.get("ref", "")
    msg = ""
    if request.method == "POST":
        tel = request.form.get("telefono", "").strip()
        pw = request.form.get("password", "").strip()
        cod = request.form.get("codigo", "").strip().upper()
        db = get_db()
        existe = db.execute("SELECT id FROM usuarios WHERE telefono=?", (tel,)).fetchone()
        if existe:
            msg = "Ese teléfono ya está registrado."
        else:
            ref_id = None
            if cod:
                padrino = db.execute("SELECT id FROM usuarios WHERE codigo_ref=?", (cod,)).fetchone()
                if padrino:
                    ref_id = padrino["id"]
            mi_cod = "R100" + tel[-4:] + str(ahora_ar().second)
            db.execute("INSERT INTO usuarios (telefono, password, codigo_ref, referido_por, creado_en) VALUES (?, ?, ?, ?, ?)",
                       (tel, generate_password_hash(pw), mi_cod, ref_id, ahora_ar().strftime("%Y-%m-%d %H:%M")))
            db.commit()
            db.close()
            return redirect(url_for("login"))
        db.close()
    return render_template_string(BASE_STYLE + """
    <div class="card" style="max-width:400px;margin:30px auto;">
      <h2 style="color:#10b981;text-align:center;">Registro Renovación 100%</h2>
      {% if msg %}<div class="alert">{{msg}}</div>{% endif %}
      <form method="post">
        <label>Teléfono</label><input name="telefono" required>
        <label>Contraseña</label><input type="password" name="password" required>
        <label>Código de Invitación (Opcional)</label><input name="codigo" value="{{ref_code}}">
        <button class="btn">Registrarme</button>
      </form>
      <p style="text-align:center;margin-top:14px;"><a href="/" style="color:#fbbf24;">Ya tengo cuenta</a></p>
    </div>
    """, msg=msg, ref_code=ref_code)
@app.route("/panel")
@login_req
def panel():
    procesar_automaticos(session["user_id"])
    sec = request.args.get("sec", "niveles")
    niv_sel = int(request.args.get("niv", 1))
    db = get_db()
    u = db.execute("SELECT * FROM usuarios WHERE id=?", (session["user_id"],)).fetchone()
    if not u:
        session.clear()
        return redirect("/login")
    activos = contar_activos(db, u["id"])
    vol_eq = volumen_equipo(db, u["id"])
    inv_propia = db.execute("SELECT COALESCE(SUM(monto), 0) FROM inversiones WHERE usuario_id=?", (u["id"],)).fetchone()[0]
    mis_invs = db.execute("SELECT * FROM inversiones WHERE usuario_id=? ORDER BY id DESC", (u["id"],)).fetchall()
    movs = db.execute("SELECT * FROM movimientos WHERE usuario_id=? ORDER BY id DESC LIMIT 20", (u["id"],)).fetchall()
    cfg = db.execute("SELECT * FROM config_banco WHERE id=1").fetchone()

    nivel_actual = 0
    for n in NIVELES:
        c = db.execute("SELECT COUNT(*) FROM inversiones WHERE usuario_id=? AND plan_id=?", (u["id"], n["id"])).fetchone()[0]
        if c > 0 and n["id"] > nivel_actual:
            nivel_actual = n["id"]

    plan_actual = next((n for n in NIVELES if n["id"] == niv_sel), NIVELES[0])
    compras_este = db.execute("SELECT COUNT(*) FROM inversiones WHERE usuario_id=? AND plan_id=?", (u["id"], niv_sel)).fetchone()[0]
    tiene_anterior = True if niv_sel == 1 else (db.execute("SELECT COUNT(*) FROM inversiones WHERE usuario_id=? AND plan_id=?", (u["id"], niv_sel - 1)).fetchone()[0] > 0)

    es_dia_promo = 18 <= ahora_ar().hour < 20
    promos_info = []
    for p in PROMOS_ESPECIALES:
        vendidos = db.execute("SELECT COUNT(*) FROM inversiones WHERE plan_id=?", (p["id"],)).fetchone()[0]
        promos_info.append({**p, "restantes": max(0, p["cupo"] - vendidos)})

    db.close()
    link_ref = request.host_url + "registro?ref=" + u["codigo_ref"]
    return render_template_string(BASE_STYLE + """
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong style="color:#fbbf24;">RENOVACIÓN 100%</strong>
        <div>
          {% if u['es_admin'] == 1 %}<a href="/admin" class="badge" style="background:#d97706;color:#fff;text-decoration:none;">ADMIN</a>{% endif %}
          <a href="/salir" style="color:#94a3b8;font-size:13px;margin-left:8px;">Salir</a>
        </div>
      </div>
      <div style="display:flex;justify-content:space-between;margin-top:12px;">
        <div><small style="color:#94a3b8;">Saldo Retirable</small><div style="font-size:22px;font-weight:bold;color:#10b981;">${{"{:,.0f}".format(u['saldo_retirable'])}}</div></div>
        <div><small style="color:#94a3b8;">Saldo Reinversión</small><div style="font-size:18px;font-weight:bold;color:#fbbf24;">${{"{:,.0f}".format(u['saldo_reinversion'])}}</div></div>
      </div>
      <div style="margin-top:8px;font-size:13px;color:#cbd5e1;">Nivel Actual: <strong>Nivel {{nivel_actual}}</strong> | Activos Directos: <strong>{{activos}}</strong></div>
      <div style="display:flex;gap:8px;margin-top:12px;">
        <a href="/recargar" class="btn">Recargar</a>
        <a href="/retirar" class="btn btn-gold">Retirar</a>
      </div>
    </div>

    {% with messages = get_flashed_messages() %}
      {% if messages %}<div class="ok">{{ messages[0] }}</div>{% endif %}
    {% endwith %}

    <div class="tabs">
      <a href="/panel?sec=niveles" class="tab {% if sec=='niveles' %}active{% endif %}">Niveles (1-13)</a>
      <a href="/panel?sec=promos" class="tab {% if sec=='promos' %}active{% endif %}">Promos Mar/Jue</a>
      <a href="/panel?sec=equipo" class="tab {% if sec=='equipo' %}active{% endif %}">Mi Equipo</a>
      <a href="/panel?sec=activos" class="tab {% if sec=='activos' %}active{% endif %}">Mis Planes</a>
      <a href="/panel?sec=historial" class="tab {% if sec=='historial' %}active{% endif %}">Historial</a>
    </div>

    {% if sec == 'niveles' %}
      <div class="tabs">
        {% for n in niveles %}
          <a href="/panel?sec=niveles&niv={{n['id']}}" class="tab {% if niv_sel==n['id'] %}active{% endif %}">N{{n['id']}}</a>
        {% endfor %}
      </div>
      <div class="card">
        <span class="badge">Nivel {{plan_actual['id']}}</span>
        <h3 style="margin:8px 0;color:#fbbf24;">{{plan_actual['nombre']}}</h3>
        <p>Valor: <strong>${{"{:,.0f}".format(plan_actual['precio'])}}</strong></p>
        <p>Pago diario: <strong>${{"{:,.0f}".format(plan_actual['diario'])}}</strong> por <strong>{{plan_actual['dias']}} días</strong></p>
        <p>Total a recibir: <strong style="color:#10b981;">${{"{:,.0f}".format(plan_actual['total'])}}</strong> (+ $1.000 bono reinversión)</p>
        <p>Requisito activos: <strong>{{plan_actual['activos']}} invitados activos</strong> (Tenés: {{activos}})</p>
        <p>Compras realizadas: <strong>{{compras_este}} / {{plan_actual['max_compras'] if plan_actual['max_compras']<999 else 'Ilimitado'}}</strong></p>
        {% if not tiene_anterior %}
          <button class="btn btn-gray" disabled>Bloqueado: Primero comprá Nivel {{niv_sel - 1}}</button>
        {% elif activos < plan_actual['activos'] %}
          <button class="btn btn-gray" disabled>Bloqueado: Faltan {{plan_actual['activos'] - activos}} activos</button>
        {% elif compras_este >= plan_actual['max_compras'] %}
          <button class="btn btn-gray" disabled>Límite de compras alcanzado</button>
        {% else %}
          <form method="post" action="/comprar/{{plan_actual['id']}}">
            <button class="btn">Invertir ${{"{:,.0f}".format(plan_actual['precio'])}}</button>
          </form>
        {% endif %}
      </div>
      {% elif sec == 'promos' %}
<div class="card">
    <h3 style="color:#fbbf24;margin-top:0;">Promociones Especiales</h3>
    {% if not es_dia_promo %}
        <div class="alert">Disponible para comprar únicamente de 18:00 a 20:00 hs.</div>
    {% endif %}
    {% for p in promos_info %}
    <div style="border-top:1px solid #3a506b;padding:12px 0;">
        <strong>{{p['nombre']}}</strong> {% if p['cupo'] < 100 %}<span class="badge">Cupos: {{p['restantes']}}/{{p['cupo']}}</span>{% endif %}
        <p>Inversión: <strong>${{"{:,.0f}".format(p['precio'])}}</strong></p>
        <p>Total a recibir en 5 días: <strong style="color:#10b981;">${{"{:,.0f}".format(p['pago_diario'] * p['dias'])}}</strong></p>
        {% if es_dia_promo and p['restantes'] > 0 and (u['saldo_retirable'] + u['saldo_reinversion']) >= p['precio'] %}
            <form method="post" action="/comprar_promo/{{p['id']}}"><button class="btn btn-gold">Comprar Promo</button></form>
        {% else %}
            <button class="btn btn-gray" disabled>{% if not es_dia_promo %}Abre a las 18:00 hs{% elif p['restantes'] <= 0 %}Cupos agotados{% else %}Saldo insuficiente{% endif %}</button>
        {% endif %}
    </div>
    {% endfor %}
</div>

    {% elif sec == 'equipo' %}
      <div class="card">
        <h3 style="color:#fbbf24;margin-top:0;">Tu Enlace de Invitación</h3>
        <input id="linkRef" value="{{link_ref}}" readonly onclick="navigator.clipboard.writeText(this.value);this.select();alert('¡Enlace copiado!');" style="cursor:pointer;">
    <button class="btn btn-gold" style="margin-top:8px;" onclick="let i=document.getElementById('linkRef');i.select();navigator.clipboard.writeText(i.value);this.innerText='¡Copiado!';setTimeout(()=>this.innerText='Copiar Enlace',2000);">Copiar Enlace</button>
        
        <p>Inversión propia total: <strong>${{"{:,.0f}".format(inv_propia)}}</strong></p>
        <p>Inversión total de tu equipo: <strong>${{"{:,.0f}".format(vol_eq)}}</strong></p>
        <p>Invitados activos: <strong>{{activos}}</strong></p>
        <hr style="border-color:#3a506b;">
        <h4>Salario Semanal (Se paga los viernes)</h4>
        <ul style="font-size:14px;padding-left:18px;">
          <li>5 activos: $2.500 / semana</li>
          <li>10 activos: $5.500 / semana</li>
          <li>15 activos: $9.000 / semana</li>
          <li>25+ activos: $15.000 / semana</li>
        </ul>
      </div>

    {% elif sec == 'activos' %}
      <div class="card">
        <h3 style="color:#fbbf24;margin-top:0;">Mis Inversiones</h3>
        {% for inv in mis_invs %}
          <div style="border-bottom:1px solid #3a506b;padding:8px 0;">
            <strong>{{inv['nombre']}}</strong> (${{"{:,.0f}".format(inv['monto'])}})
            <div>Progreso: {{inv['dias_pagados']}} / {{inv['dias_totales']}} días - Pago: ${{"{:,.0f}".format(inv['diario'])}}/día</div>
          </div>
        {% else %}<p>Aún no tenés planes comprados.</p>{% endfor %}
      </div>

    {% elif sec == 'historial' %}
      <div class="card">
        <h3 style="color:#fbbf24;margin-top:0;">Últimos Movimientos</h3>
        {% for m in movs %}
          <div style="border-bottom:1px solid #3a506b;padding:6px 0;font-size:13px;">
            <div>{{m['detalle']}}</div>
            <small style="color:#94a3b8;">{{m['fecha']}} | <strong style="color:#10b981;">${{"{:,.0f}".format(m['monto'])}}</strong></small>
          </div>
        {% endfor %}
      </div>
    {% endif %}
    <div style="text-align:center;margin-top:15px;"><a href="{{cfg['telegram_soporte']}}" target="_blank" style="color:#38bdf8;font-size:14px;">Soporte Oficial Telegram</a></div>
    """, u=u, sec=sec, niv_sel=niv_sel, niveles=NIVELES, plan_actual=plan_actual, activos=activos, vol_eq=vol_eq,
         inv_propia=inv_propia, compras_este=compras_este, tiene_anterior=tiene_anterior, nivel_actual=nivel_actual,
         es_dia_promo=es_dia_promo, promos_info=promos_info, link_ref=link_ref, mis_invs=mis_invs, movs=movs, cfg=cfg)
@app.route("/comprar/<int:plan_id>", methods=["POST"])
@login_req
def comprar(plan_id):
    plan = next((n for n in NIVELES if n["id"] == plan_id), None)
    if not plan:
        return redirect(url_for("panel"))
    db = get_db()
    u = db.execute("SELECT * FROM usuarios WHERE id=?", (session["user_id"],)).fetchone()
    activos = contar_activos(db, u["id"])
    compras_este = db.execute("SELECT COUNT(*) FROM inversiones WHERE usuario_id=? AND plan_id=?", (u["id"], plan_id)).fetchone()[0]
    tiene_ant = True if plan_id == 1 else (db.execute("SELECT COUNT(*) FROM inversiones WHERE usuario_id=? AND plan_id=?", (u["id"], plan_id - 1)).fetchone()[0] > 0)

    total_disp = u["saldo_retirable"] + u["saldo_reinversion"]
    if not tiene_ant or activos < plan["activos"] or compras_este >= plan["max_compras"]:
        flash("No cumplís los requisitos para este nivel.")
    elif total_disp < plan["precio"]:
        flash("Saldo insuficiente. Recargá primero.")
    else:
        usar_reinv = min(u["saldo_reinversion"], plan["precio"])
        usar_ret = plan["precio"] - usar_reinv
        db.execute("UPDATE usuarios SET saldo_reinversion = saldo_reinversion - ? + 1000, saldo_retirable = saldo_retirable - ? WHERE id=?",
                   (usar_reinv, usar_ret, u["id"]))
        db.execute("INSERT INTO inversiones (usuario_id, plan_id, nombre, monto, diario, dias_totales, ultimo_pago) VALUES (?, ?, ?, ?, ?, ?, ?)",
                   (u["id"], plan["id"], plan["nombre"], plan["precio"], plan["diario"], plan["dias"], ""))
        db.execute("INSERT INTO movimientos (usuario_id, detalle, monto, fecha) VALUES (?, ?, ?, ?)",
                   (u["id"], f"Compra {plan['nombre']} (+$1.000 bono reinversión)", -plan["precio"], ahora_ar().strftime("%Y-%m-%d %H:%M")))
        db.commit()
        flash(f"¡Compraste {plan['nombre']}! Se sumaron $1.000 a tu saldo de reinversión.")
    db.close()
    return redirect(url_for("panel", sec="niveles", niv=plan_id))

@app.route("/comprar_promo/<int:promo_id>", methods=["POST"])
@login_req
def comprar_promo(promo_id):
    p = next((x for x in PROMOS_ESPECIALES if x["id"] == promo_id), None)
    db = get_db()
    u = db.execute("SELECT * FROM usuarios WHERE id=?", (session["user_id"],)).fetchone()
    vendidos = db.execute("SELECT COUNT(*) FROM inversiones WHERE plan_id=?", (promo_id,)).fetchone()[0] if p else 0
    total_disp = u["saldo_retirable"] + u["saldo_reinversion"]
    if not p or not (18 <= ahora_ar().hour < 20) or vendidos >= p["cupo"] or total_disp < p["precio"]:
        flash("No se pudo comprar la promoción.")
    else:
        usar_reinv = min(u["saldo_reinversion"], p["precio"])
        usar_ret = p["precio"] - usar_reinv
        db.execute("UPDATE usuarios SET saldo_reinversion=saldo_reinversion-?, saldo_retirable=saldo_retirable-? WHERE id=?", (usar_reinv, usar_ret, u["id"]))
        db.execute("INSERT INTO inversiones (usuario_id, plan_id, nombre, monto, pago_diario, dias_totales, dias_pagados, ultimo_pago, activa) VALUES (?,?,?,?,?,?,0,?,1)", (u["id"], p["id"], p["nombre"], p["precio"], p["pago_diario"], p["dias"], ahora_ar().strftime("%Y-%m-%d")))
        db.commit()
        flash("¡Promo adquirida con éxito!")
    db.close()
    return redirect(url_for("panel", sec="promos"))
@app.route("/recargar", methods=["GET", "POST"])
@login_req
def recargar():
    db = get_db()
    cfg = db.execute("SELECT * FROM config_banco WHERE id=1").fetchone()
    if request.method == "POST":
        monto = float(request.form.get("monto", 0))
        file = request.files.get("comprobante")
        fname = ""
        if file and file.filename:
            fname = f"{session['user_id']}_{int(ahora_ar().timestamp())}_{secure_filename(file.filename)}"
            file.save(os.path.join(UPLOAD_FOLDER, fname))
        if monto >= 3000:
            db.execute("INSERT INTO recargas (usuario_id, monto, comprobante, fecha) VALUES (?, ?, ?, ?)",
                       (session["user_id"], monto, fname, ahora_ar().strftime("%Y-%m-%d %H:%M")))
            db.commit()
            db.close()
            flash("Recarga enviada. Aguardá aprobación del administrador.")
            return redirect(url_for("panel"))
    db.close()
    return render_template_string(BASE_STYLE + """
    <div class="card">
      <h3 style="color:#fbbf24;">Recargar Saldo</h3>
    <p>Alias: <strong id="al">{{cfg['alias']}}</strong> <button type="button" onclick="navigator.clipboard.writeText(document.getElementById('al').innerText);alert('Alias copiado')" style="background:#fbbf24;color:#000;border:none;padding:4px 10px;border-radius:6px;font-weight:bold;margin-left:6px;">Copiar</button></p>
    <p>CVU/CBU: <strong id="cb">{{cfg['cbu']}}</strong> <button type="button" onclick="navigator.clipboard.writeText(document.getElementById('cb').innerText);alert('CVU copiado')" style="background:#fbbf24;color:#000;border:none;padding:4px 10px;border-radius:6px;font-weight:bold;margin-left:6px;">Copiar</button></p>
    <p>Titular: <strong>{{cfg['titular']}}</strong></p>
    <form method="post" enctype="multipart/form-data">
        <label>Monto a recargar (mínimo $3.000)</label><input type="number" name="monto" min="3000" required>
        <label>Comprobante de transferencia</label><input type="file" name="comprobante" accept="image/*" required>
        <button class="btn">Enviar Comprobante</button>
    </form>
    <p style="text-align:center;margin-top:16px;"><a href="{{ url_for('panel') }}" style="color:#ffffff;font-size:18px;font-weight:bold;text-decoration:none;border:2px solid #fbbf24;padding:10px 24px;border-radius:8px;display:inline-block;">Volver</a></p>
</div>
""", cfg=cfg)

@app.route("/retirar", methods=["GET", "POST"])
@login_req
def retirar():
    ahora = ahora_ar()
    en_horario = (ahora.weekday() in [0, 1, 2, 3, 4]) and (12 <= ahora.hour < 16)
    db = get_db()
    u = db.execute("SELECT * FROM usuarios WHERE id=?", (session["user_id"],)).fetchone()
    max_retirable = min(15000, u["saldo_retirable"] * 0.5) if u["saldo_retirable"] > 5000 else 0

    if request.method == "POST":
        monto = float(request.form.get("monto", 0))
        alias = request.form.get("alias", "").strip()
        if not en_horario:
            flash("Fuera de horario. Retiros de Lunes a Viernes de 12:00 a 16:00 hs.")
        elif monto <= 0 or monto > max_retirable:
            flash("Monto inválido. Recordá que podés retirar hasta el 50% (máx $15.000) si superás $5.000.")
        else:
            ret = round(monto * 0.05, 2)
            neto = monto - ret
            db.execute("UPDATE usuarios SET saldo_retirable = saldo_retirable - ? WHERE id=?", (monto, u["id"]))
            db.execute("INSERT INTO retiros (usuario_id, monto_solicitado, retencion, monto_neto, alias_cbu, fecha) VALUES (?, ?, ?, ?, ?, ?)",
                       (u["id"], monto, ret, neto, alias, ahora.strftime("%Y-%m-%d %H:%M")))
            db.commit()
            db.close()
            flash(f"Retiro solicitado por ${monto:,.0f} (Recibís ${neto:,.0f} tras 5% retención).")
            return redirect(url_for("panel"))
    db.close()
    return render_template_string(BASE_STYLE + """
    <div class="card">
      <h3 style="color:#fbbf24;">Solicitar Retiro</h3>
      <p style="font-size:13px;color:#cbd5e1;">Horario: Lunes a Viernes de 12:00 a 16:00 hs.<br>Regla: Debés superar $5.000. Podés retirar hasta el 50% (tope $15.000/día). Retención 5%.</p>
      <p>Tu Saldo Retirable: <strong>${{"{:,.0f}".format(u['saldo_retirable'])}}</strong></p>
      <p>Disponible hoy para retirar: <strong style="color:#10b981;">${{"{:,.0f}".format(max_retirable)}}</strong></p>
      {% if not en_horario %}
        <div class="alert">Retiro fuera de horario (Habilitado Lun-Vie 12:00 a 16:00 hs).</div>
      {% elif max_retirable <= 0 %}
        <div class="alert">Necesitás superar los $5.000 de saldo para habilitar el retiro.</div>
      {% else %}
        <form method="post">
           <label>Monto a retirar</label><input type="number" name="monto" max="{{ max_retirable }}" required>          <button class="btn">Solicitar Retiro</button>
</form>
    {% endif %}
    <p style="text-align:center;margin-top:16px;"><a href="{{ url_for('panel') }}" style="color:#ffffff;font-size:18px;font-weight:bold;text-decoration:none;border:2px solid #fbbf24;padding:10px 24px;border-radius:8px;display:inline-block;">Volver</a></p>
</div>
""", u=u, en_horario=en_horario, max_retirable=max_retirable)
@app.route("/admin", methods=["GET", "POST"])
@login_req
def admin():
    if session.get("es_admin") != 1:
        return redirect(url_for("panel"))
    db = get_db()
    if request.method == "POST":
        accion = request.form.get("accion")
        if accion == "config":
            db.execute("UPDATE config_banco SET alias=?, cbu=?, titular=?, telegram_soporte=? WHERE id=1",
                       (request.form["alias"], request.form["cbu"], request.form["titular"], request.form["telegram"]))
        elif accion == "aprobar_rec":
            rid = request.form["id"]
            rec = db.execute("SELECT * FROM recargas WHERE id=? AND estado='pendiente'", (rid,)).fetchone()
            if rec:
                db.execute("UPDATE recargas SET estado='aprobada' WHERE id=?", (rid,))
                db.execute("UPDATE usuarios SET saldo_retirable = saldo_retirable + ? WHERE id=?", (rec["monto"], rec["usuario_id"]))
        elif accion == "rechazar_rec":
            db.execute("UPDATE recargas SET estado='rechazada' WHERE id=?", (request.form["id"],))
        elif accion == "pagar_ret":
            db.execute("UPDATE retiros SET estado='pagado' WHERE id=?", (request.form["id"],))
        db.commit()

    recs = db.execute("SELECT r.*, u.telefono FROM recargas r JOIN usuarios u ON r.usuario_id=u.id WHERE r.estado='pendiente'").fetchall()
    rets = db.execute("SELECT r.*, u.telefono FROM retiros r JOIN usuarios u ON r.usuario_id=u.id WHERE r.estado='pendiente'").fetchall()
    cfg = db.execute("SELECT * FROM config_banco WHERE id=1").fetchone()
    db.close()
    return render_template_string(BASE_STYLE + """
    <div class="card">
      <div style="display:flex;justify-content:space-between;"><strong>PANEL ADMIN</strong><a href="/panel" style="color:#fbbf24;">Volver a App</a></div>
    </div>
    <div class="card">
      <h4>Recargas Pendientes</h4>
      {% for r in recs %}
        <div style="border-bottom:1px solid #3a506b;padding:8px 0;">
          Tel: <strong>{{r['telefono']}}</strong> - Monto: <strong>${{"{:,.0f}".format(r['monto'])}}</strong>
          {% if r['comprobante'] %}<div><a href="/static/comprobantes/{{r['comprobante']}}" target="_blank" style="color:#38bdf8;">Ver Comprobante</a></div>{% endif %}
          <form method="post" style="display:flex;gap:6px;margin-top:6px;">
            <input type="hidden" name="id" value="{{r['id']}}">
            <button name="accion" value="aprobar_rec" class="btn">Aprobar</button>
            <button name="accion" value="rechazar_rec" class="btn btn-gray">Rechazar</button>
          </form>
        </div>
      {% else %}<p>Sin recargas pendientes.</p>{% endfor %}
    </div>
    <div class="card">
      <h4>Retiros Pendientes</h4>
      {% for rt in rets %}
        <div style="border-bottom:1px solid #3a506b;padding:8px 0;">
          Tel: <strong>{{rt['telefono']}}</strong> | Neto a pagar: <strong style="color:#10b981;">${{"{:,.0f}".format(rt['monto_neto'])}}</strong><br>
          Alias/CBU: <strong>{{rt['alias_cbu']}}</strong>
          <form method="post" style="margin-top:6px;">
            <input type="hidden" name="id" value="{{rt['id']}}">
            <button name="accion" value="pagar_ret" class="btn btn-gold">Marcar Pagado</button>
          </form>
        </div>
      {% else %}<p>Sin retiros pendientes.</p>{% endfor %}
    </div>
    <div class="card">
      <h4>Datos de Cobro y Soporte</h4>
      <form method="post">
        <input type="hidden" name="accion" value="config">
        <label>Alias</label><input name="alias" value="{{cfg['alias']}}">
        <label>CVU/CBU</label><input name="cbu" value="{{cfg['cbu']}}">
        <label>Titular</label><input name="titular" value="{{cfg['titular']}}">
        <label>Link Telegram Soporte</label><input name="telegram" value="{{cfg['telegram_soporte']}}">
        <button class="btn">Guardar Datos</button>
      </form>
    </div>
    """, recs=recs, rets=rets, cfg=cfg)

@app.route("/salir")
def salir():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
