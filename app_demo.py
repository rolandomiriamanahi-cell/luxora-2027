import os
import time
import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "luxora_2027_clave_super_segura")
DB_PATH = "usuarios-demo.db"
ADMIN_CLAVE = os.environ.get("ADMIN_CLAVE", "luxora2027")

CATALOGO = [
    {"nombre": "Amatista", "precio": 10000, "diario": 3800, "dias": 5, "total": 19000, "max": 1, "ok": True},
    {"nombre": "Rubí", "precio": 20000, "diario": 6000, "dias": 5, "total": 30000, "max": 1, "ok": True},
    {"nombre": "Esmeralda", "precio": 30000, "diario": 4300, "dias": 10, "total": 43000, "max": 1, "ok": True},
    {"nombre": "Zafiro", "precio": 50000, "diario": 6500, "dias": 10, "total": 65000, "max": 2, "ok": True},
    {"nombre": "Topacio", "precio": 80000, "diario": 10000, "dias": 10, "total": 100000, "max": 2, "ok": True},
    {"nombre": "Aguamarina", "precio": 120000, "diario": 11000, "dias": 15, "total": 165000, "max": 3, "ok": True},
    {"nombre": "Granate", "precio": 150000, "diario": 14000, "dias": 15, "total": 210000, "max": 3, "ok": True},
    {"nombre": "Ópalo", "precio": 180000, "diario": 12500, "dias": 20, "total": 250000, "max": 3, "ok": True},
    {"nombre": "Turmalina", "precio": 220000, "diario": 15000, "dias": 20, "total": 300000, "max": 3, "ok": True},
    {"nombre": "Tanzanita", "precio": 250000, "diario": 12000, "dias": 30, "total": 360000, "max": 3, "ok": True},
    {"nombre": "Diamante blanco", "precio": 300000, "diario": 15000, "dias": 30, "total": 450000, "max": 1, "ok": True},
    {"nombre": "Diamante rosa", "precio": 350000, "diario": 14000, "dias": 40, "total": 560000, "max": 1, "ok": True},
    {"nombre": "Diamante azul", "precio": 400000, "diario": 16000, "dias": 50, "total": 800000, "max": 1, "ok": True},
    {"nombre": "Diamante negro", "precio": 500000, "diario": 18000, "dias": 50, "total": 900000, "max": 1, "ok": True},
    {"nombre": "Diamante dorado", "precio": 600000, "diario": 23000, "dias": 70, "total": 1610000, "max": 1, "ok": False},
]

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            celular TEXT UNIQUE,
            nombre TEXT DEFAULT '',
            clave_hash TEXT,
            saldo REAL DEFAULT 0,
            referido_por TEXT DEFAULT '',
            ultimo_checkin TEXT DEFAULT '',
            creado_en TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS compras_joyas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            joya TEXT,
            precio REAL,
            diario REAL,
            dias INTEGER,
            dias_cobrados INTEGER DEFAULT 0,
            ultimo_pago_ts INTEGER DEFAULT 0,
            creado_ts INTEGER,
            fecha TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            tipo TEXT,
            monto REAL,
            estado TEXT DEFAULT 'Aprobado',
            detalle TEXT DEFAULT '',
            fecha TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS config_pago (
            return render_template_string("""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LUXORA 2027 - Acceso</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; display: flex; justify-content: center; align-items: center; background: #120b1f; color: #fff; font-family: Arial, sans-serif; padding: 20px; }
  .box { width: 100%; max-width: 380px; text-align: center; }
  .gem { width: 72px; height: 72px; margin: 0 auto 12px; display: block; }
  .title { margin: 0; font-size: 32px; letter-spacing: 6px; color: #e5c158; font-weight: bold; }
  .year { margin: 4px 0 10px; font-size: 16px; letter-spacing: 6px; color: #e5c158; }
  .sub { margin: 0 0 26px; font-size: 15px; color: #e9d8fd; }
  .lbl { display: block; text-align: left; font-size: 14px; color: #f3e8ff; margin: 14px 0 6px; }
  .campo { position: relative; }
  .campo input { width: 100%; padding: 14px 16px; border-radius: 12px; background: #241738; color: #fff; border: 1px solid #4c3275; font-size: 16px; outline: none; }
  .campo input::placeholder { color: #a78bfa; }
  .campo input:focus { border-color: #d4af37; }
  .con-ojo { padding-right: 48px !important; }
  .ojo { position: absolute; right: 8px; top: 50%; transform: translateY(-50%); background: none; border: 0; color: #c4b5fd; padding: 8px; cursor: pointer; display: flex; align-items: center; }
  .btn { width: 100%; padding: 15px; margin-top: 22px; border: 0; border-radius: 12px; background: linear-gradient(135deg, #7c3aed, #6d28d9); color: #fff; font-size: 16px; font-weight: bold; letter-spacing: 1px; cursor: pointer; }
  .forgot { display: inline-block; margin-top: 18px; color: #fff; font-size: 15px; text-decoration: none; }
  hr { border: 0; border-top: 1px solid #352254; margin: 22px 0; }
  .crear { background: none; border: 0; color: #e5c158; font-size: 16px; font-weight: bold; cursor: pointer; padding: 6px 12px; }
  .err { color: #fda4af; font-size: 14px; font-weight: bold; margin: 0 0 12px; }
</style>
</head>
<body>
  <div class="box">
    <svg class="gem" viewBox="0 0 100 100">
      <polygon points="28,15 72,15 92,38 50,88 8,38" fill="#6d28d9" stroke="#e5c158" stroke-width="4"/>
      <polygon points="28,15 50,38 8,38" fill="#8b5cf6" stroke="#e5c158" stroke-width="2"/>
      <polygon points="72,15 92,38 50,38" fill="#5b21b6" stroke="#e5c158" stroke-width="2"/>
      <polygon points="28,15 72,15 50,38" fill="#a78bfa" stroke="#e5c158" stroke-width="2"/>
      <polygon points="8,38 50,38 50,88" fill="#7c3aed" stroke="#e5c158" stroke-width="2"/>
      <polygon points="92,38 50,38 50,88" fill="#4c1d95" stroke="#e5c158" stroke-width="2"/>
    </svg>
    <div class="title">LUXORA</div>
    <div class="year">2027</div>
    <p class="sub">Bienvenida a Luxora</p>
    {% if mensaje %}<p class="err">{{ mensaje }}</p>{% endif %}
    <form method="post">
      <label class="lbl">Número de celular</label>
      <div class="campo">
        <input name="celular" placeholder="Ingresá tu número" required>
      </div>
      <label class="lbl">Contraseña</label>
      <div class="campo">
        <input id="cIng" class="con-ojo" name="clave" type="password" placeholder="••••••••" required>
        <button type="button" class="ojo" onclick="const c=document.getElementById('cIng');c.type=c.type==='password'?'text':'password'">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/>
            <circle cx="12" cy="12" r="3"/>
          </svg>
        </button>
      </div>
      <button type="submit" name="accion" value="ingreso" class="btn">INICIAR SESIÓN</button>
      <a class="forgot" href="/recuperar">¿Olvidaste tu contraseña?</a>
      <hr>
      <button type="submit" name="accion" value="registro" class="crear">Crear cuenta</button>
    </form>
  </div>
</body>
</html>""", mensaje=mensaje)
        return db.execute("SELECT * FROM usuarios WHERE id = ?", (uid,)).fetchone()
@app.route("/")
def inicio():
    if "uid" in session:
        return redirect(url_for("principal"))
    return redirect(url_for("acceso"))

@app.route("/acceso", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def acceso():
    error = ""
    if request.method == "POST":
        celular = request.form.get("celular", "").strip()
        clave = request.form.get("clave", "")
        with get_db() as db:
            u = db.execute("SELECT * FROM usuarios WHERE celular = ?", (celular,)).fetchone()
        if u and u["clave_hash"] and check_password_hash(u["clave_hash"], clave):
            session["uid"] = u["id"]
            return redirect(url_for("principal"))
        error = "Celular o contraseña incorrectos."
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LUXORA 2027 - Ingreso</title>
    <style>*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;display:flex;justify-content:center;align-items:center;background:#160F23;color:#fff;font-family:Arial,sans-serif;padding:18px}}.box{{background:#503477;border:1px solid rgba(224,195,255,.55);border-radius:22px;padding:28px 22px;width:100%;max-width:390px;text-align:center;box-shadow:0 0 28px rgba(168,118,224,.35)}}.gem{{font-size:50px;filter:drop-shadow(0 0 14px rgba(255,255,255,.85));margin-bottom:4px}}h1{{margin:0 0 18px;font-size:26px;letter-spacing:3px;color:#fff}}.campo{{position:relative;margin:11px 0}}input{{width:100%;padding:15px 16px;border-radius:14px;background:rgba(22,15,35,.68);color:#fff;border:1px solid #c99eff;font-size:16px;outline:none}}input::placeholder{{color:#e5d4ff}}input:focus{{border-color:#fff;box-shadow:0 0 10px rgba(224,195,255,.5)}}.con-ojo{{padding-right:52px}}.ojo{{position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:0;color:#fff;padding:8px;cursor:pointer;display:flex;align-items:center}}.btn{{width:100%;padding:15px;margin-top:10px;border:0;border-radius:14px;background:linear-gradient(135deg,#9b5de5,#c77dff);color:#fff;font-size:17px;font-weight:bold;cursor:pointer;box-shadow:0 4px 16px rgba(199,125,255,.4)}}.links{{margin-top:18px;display:flex;flex-direction:column;gap:12px;font-size:15px}}a{{color:#fff;text-decoration:underline}}.err{{color:#ffd1d1;font-size:14px;font-weight:bold;margin:0 0 10px}}</style></head><body><div class="box">
    <div class="gem">💎</div><h1>LUXORA 2027</h1>{f'<p class="err">{error}</p>' if error else ''}
    <form method="post"><div class="campo"><input name="celular" placeholder="Número de celular" required></div>
    <div class="campo"><input id="cIng" class="con-ojo" name="clave" type="password" placeholder="Contraseña" required><button type="button" class="ojo" onclick="ver('cIng')" aria-label="Mostrar contraseña"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
    <button type="submit" class="btn">Ingresar</button></form>
    <div class="links"><a href="/registro">Crear cuenta nueva</a><a href="/recuperar">Olvidé mi clave</a></div></div>
            r<script>function ver(id){{const i=document.getElementById(id);i.type=i.type==='password'?'text':'password';}}</script></body></html>"""
@app.route("/registro", methods=["GET", "POST"])
def registro():
    error = ""
    ref = request.args.get("ref", "")
    if request.method == "POST":
        celular = request.form.get("celular", "").strip()
        clave = request.form.get("clave", "")
        clave2 = request.form.get("clave2", "")
        ref = request.form.get("ref", "").strip()
        if len(celular) < 6 or len(clave) < 4:
            error = "Ingresá un celular válido y clave de al menos 4 caracteres."
        elif clave != clave2:
            error = "Las contraseñas no coinciden."
        else:
            try:
                with get_db() as db:
                    cur = db.execute("INSERT INTO usuarios (celular, clave_hash, saldo, referido_por) VALUES (?, ?, 0, ?)", (celular, generate_password_hash(clave), ref))
                    session["uid"] = cur.lastrowid
                return redirect(url_for("principal"))
            except sqlite3.IntegrityError:
                error = "Ese número de celular ya está registrado."
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LUXORA 2027 - Registro</title>
    <style>*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;display:flex;justify-content:center;align-items:center;background:#160F23;color:#fff;font-family:Arial,sans-serif;padding:18px}}.box{{background:#503477;border:1px solid rgba(224,195,255,.55);border-radius:22px;padding:28px 22px;width:100%;max-width:390px;text-align:center;box-shadow:0 0 28px rgba(168,118,224,.35)}}.gem{{font-size:50px;filter:drop-shadow(0 0 14px rgba(255,255,255,.85));margin-bottom:4px}}h1{{margin:0 0 18px;font-size:23px;letter-spacing:2px;color:#fff}}.campo{{position:relative;margin:11px 0}}input{{width:100%;padding:15px 16px;border-radius:14px;background:rgba(22,15,35,.68);color:#fff;border:1px solid #c99eff;font-size:16px;outline:none}}input::placeholder{{color:#e5d4ff}}input:focus{{border-color:#fff;box-shadow:0 0 10px rgba(224,195,255,.5)}}.con-ojo{{padding-right:52px}}.ojo{{position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:0;color:#fff;padding:8px;cursor:pointer;display:flex;align-items:center}}.btn{{width:100%;padding:15px;margin-top:10px;border:0;border-radius:14px;background:linear-gradient(135deg,#9b5de5,#c77dff);color:#fff;font-size:17px;font-weight:bold;cursor:pointer;box-shadow:0 4px 16px rgba(199,125,255,.4)}}.links{{margin-top:18px;font-size:15px}}a{{color:#d4af37;text-decoration:underline}}.err{{color:#ffd1d1;font-size:14px;font-weight:bold;margin:0 0 10px}}</style></head><body><div class="box">
    <div class="gem">💎</div><h1>Bienvenido a LUXORA 2027</h1>{f'<p class="err">{error}</p>' if error else ''}
    <form method="post"><input type="hidden" name="ref" value="{ref}">
    <div class="campo"><input name="celular" placeholder="Número de celular" required></div>
    <div class="campo"><input id="cReg1" class="con-ojo" name="clave" type="password" placeholder="Contraseña" required><button type="button" class="ojo" onclick="ver('cReg1')" aria-label="Mostrar contraseña"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
    <div class="campo"><input id="cReg2" class="con-ojo" name="clave2" type="password" placeholder="Repetir contraseña" required><button type="button" class="ojo" onclick="ver('cReg2')" aria-label="Mostrar repetir contraseña"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
    <button type="submit" class="btn">Registrarme</button></form>
    <div class="links"><a href="/acceso">Volver a iniciar sesión</a></div></div>
    <script>function ver(id){{const i=document.getElementById(id);i.type=i.type==='password'?'text':'password';}}</script></body></html>"""
@app.route("/salir", methods=["POST", "GET"])
def salir():
    session.clear()
    return redirect(url_for("acceso"))

@app.route("/principal")
def principal():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    saldo_txt = f"{int(u['saldo']):,}".replace(",", ".")
    return render_template("principal.html", uid=u["id"], saldo=saldo_txt, usuario=u)

@app.route("/api/adquirir", methods=["POST"])
def api_adquirir():
    u = usuario_actual()
    if not u:
        return jsonify({"error": "Sesión expirada. Volvé a iniciar sesión."}), 401
    data = request.get_json(silent=True) or {}
    nombre = (data.get("nombre") or data.get("joya") or "").strip().lower()
    item = next((x for x in CATALOGO if x["nombre"].lower() == nombre), None)
    if not item:
        return jsonify({"error": "Joya no encontrada."}), 404
    if not item["ok"]:
     return jsonify({"error": "Esta joya estará disponible próximamente."}), 400
    with get_db() as db:
        activas = db.execute("SELECT COUNT(*) FROM compras_joyas WHERE usuario_id = ? AND joya = ? AND dias_cobrados < dias", (u["id"], item["nombre"])).fetchone()[0]
        if activas >= item["max"]:
            return jsonify({"error": f"Alcanzaste el máximo permitido ({item['max']}) para {item['nombre']}."}), 400
        if u["saldo"] < item["precio"]:
            return jsonify({"error": f"Saldo insuficiente. Necesitás ${item['precio']:,} y tenés ${int(u['saldo']):,}."}), 400
        ahora = int(time.time())
        db.execute("UPDATE usuarios SET saldo = saldo - ? WHERE id = ?", (item["precio"], u["id"]))
        db.execute("INSERT INTO compras_joyas (usuario_id, joya, precio, diario, dias, creado_ts, ultimo_pago_ts) VALUES (?, ?, ?, ?, ?, ?, ?)", (u["id"], item["nombre"], item["precio"], item["diario"], item["dias"], ahora, ahora))
        db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Compra de joya', ?, 'Aprobado', ?)", (u["id"], -item["precio"], item["nombre"]))
    return jsonify({"mensaje": f"¡{item['nombre']} adquirida con éxito!"})
@app.route("/api/coleccion")
def api_coleccion():
    u = usuario_actual()
    if not u:
        return jsonify({"error": "No autorizado"}), 401
    with get_db() as db:
        filas = db.execute("SELECT * FROM compras_joyas WHERE usuario_id = ? ORDER BY id DESC", (u["id"],)).fetchall()
    joyas_txt, importes, fechas, detalle = [], [], [], []
    for f in filas:
        joyas_txt.append(f["joya"])
        importes.append(f["precio"])
        fechas.append(f["fecha"])
        pct = (f["dias_cobrados"] / f["dias"] * 100) if f["dias"] else 0
        fin_ts = (f["creado_ts"] or 0) + f["dias"] * 86400
        detalle.append({"nombre": f["joya"], "dias_pasados": f["dias_cobrados"], "dias_totales": f["dias"], "dias_restantes": max(0, f["dias"] - f["dias_cobrados"]), "diario": f["diario"], "cobrado": f["dias_cobrados"] * f["diario"], "progreso": pct, "fin_ts": fin_ts})
    return jsonify({"saldo": f"{int(u['saldo']):,}".replace(",", "."), "joyas": joyas_txt, "importes": importes, "fechas": fechas, "detalle": detalle})

@app.route("/api/sorteos-demo/<int:tablero>", methods=["GET", "POST"])
def api_sorteos_demo(tablero):
    u = usuario_actual()
    if not u:
        return jsonify({"error": "No autorizado"}), 401
    with get_db() as db:
        if request.method == "POST":
            num = int((request.get_json(silent=True) or {}).get("numero", 0))
            if 1 <= num <= 50:
                try:
                    db.execute("INSERT INTO sorteos_demo (tablero, numero, usuario_id, estado) VALUES (?, ?, ?, 'pendiente')", (tablero, num, u["id"]))
                except sqlite3.IntegrityError:
                    return jsonify({"error": "Número ocupado"}), 400
        filas = db.execute("SELECT numero, estado FROM sorteos_demo WHERE tablero = ?", (tablero,)).fetchall()
    return jsonify({"ocupados": [f["numero"] for f in filas], "estados": {str(f["numero"]): f["estado"] for f in filas}})

import os
import time
import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "luxora_2027_clave_super_segura")
DB_PATH = "usuarios-demo.db"
ADMIN_CLAVE = os.environ.get("ADMIN_CLAVE", "luxora2027")

CATALOGO = [
    {"nombre": "Amatista", "precio": 10000, "diario": 3800, "dias": 5, "total": 19000, "max": 1, "ok": True},
    {"nombre": "Rubí", "precio": 20000, "diario": 6000, "dias": 5, "total": 30000, "max": 1, "ok": True},
    {"nombre": "Esmeralda", "precio": 30000, "diario": 4300, "dias": 10, "total": 43000, "max": 1, "ok": True},
    {"nombre": "Zafiro", "precio": 50000, "diario": 6500, "dias": 10, "total": 65000, "max": 2, "ok": True},
    {"nombre": "Topacio", "precio": 80000, "diario": 10000, "dias": 10, "total": 100000, "max": 2, "ok": True},
    {"nombre": "Aguamarina", "precio": 120000, "diario": 11000, "dias": 15, "total": 165000, "max": 3, "ok": True},
    {"nombre": "Granate", "precio": 150000, "diario": 14000, "dias": 15, "total": 210000, "max": 3, "ok": True},
    {"nombre": "Ópalo", "precio": 180000, "diario": 12500, "dias": 20, "total": 250000, "max": 3, "ok": True},
    {"nombre": "Turmalina", "precio": 220000, "diario": 15000, "dias": 20, "total": 300000, "max": 3, "ok": True},
    {"nombre": "Tanzanita", "precio": 250000, "diario": 12000, "dias": 30, "total": 360000, "max": 3, "ok": True},
    {"nombre": "Diamante blanco", "precio": 300000, "diario": 15000, "dias": 30, "total": 450000, "max": 1, "ok": True},
    {"nombre": "Diamante rosa", "precio": 350000, "diario": 14000, "dias": 40, "total": 560000, "max": 1, "ok": True},
    {"nombre": "Diamante azul", "precio": 400000, "diario": 16000, "dias": 50, "total": 800000, "max": 1, "ok": True},
    {"nombre": "Diamante negro", "precio": 500000, "diario": 18000, "dias": 50, "total": 900000, "max": 1, "ok": True},
    {"nombre": "Diamante dorado", "precio": 600000, "diario": 23000, "dias": 70, "total": 1610000, "max": 1, "ok": False},
]

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            celular TEXT UNIQUE,
            nombre TEXT DEFAULT '',
            clave_hash TEXT,
            saldo REAL DEFAULT 0,
            referido_por TEXT DEFAULT '',
            ultimo_checkin TEXT DEFAULT '',
            creado_en TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS compras_joyas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            joya TEXT,
            precio REAL,
            diario REAL,
            dias INTEGER,
            dias_cobrados INTEGER DEFAULT 0,
            ultimo_pago_ts INTEGER DEFAULT 0,
            creado_ts INTEGER,
            fecha TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            tipo TEXT,
            monto REAL,
            estado TEXT DEFAULT 'Aprobado',
            detalle TEXT DEFAULT '',
            fecha TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS config_pago (
            return render_template_string("""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LUXORA 2027 - Acceso</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; display: flex; justify-content: center; align-items: center; background: #120b1f; color: #fff; font-family: Arial, sans-serif; padding: 20px; }
  .box { width: 100%; max-width: 380px; text-align: center; }
  .gem { width: 72px; height: 72px; margin: 0 auto 12px; display: block; }
  .title { margin: 0; font-size: 32px; letter-spacing: 6px; color: #e5c158; font-weight: bold; }
  .year { margin: 4px 0 10px; font-size: 16px; letter-spacing: 6px; color: #e5c158; }
  .sub { margin: 0 0 26px; font-size: 15px; color: #e9d8fd; }
  .lbl { display: block; text-align: left; font-size: 14px; color: #f3e8ff; margin: 14px 0 6px; }
  .campo { position: relative; }
  .campo input { width: 100%; padding: 14px 16px; border-radius: 12px; background: #241738; color: #fff; border: 1px solid #4c3275; font-size: 16px; outline: none; }
  .campo input::placeholder { color: #a78bfa; }
  .campo input:focus { border-color: #d4af37; }
  .con-ojo { padding-right: 48px !important; }
  .ojo { position: absolute; right: 8px; top: 50%; transform: translateY(-50%); background: none; border: 0; color: #c4b5fd; padding: 8px; cursor: pointer; display: flex; align-items: center; }
  .btn { width: 100%; padding: 15px; margin-top: 22px; border: 0; border-radius: 12px; background: linear-gradient(135deg, #7c3aed, #6d28d9); color: #fff; font-size: 16px; font-weight: bold; letter-spacing: 1px; cursor: pointer; }
  .forgot { display: inline-block; margin-top: 18px; color: #fff; font-size: 15px; text-decoration: none; }
  hr { border: 0; border-top: 1px solid #352254; margin: 22px 0; }
  .crear { background: none; border: 0; color: #e5c158; font-size: 16px; font-weight: bold; cursor: pointer; padding: 6px 12px; }
  .err { color: #fda4af; font-size: 14px; font-weight: bold; margin: 0 0 12px; }
</style>
</head>
<body>
  <div class="box">
    <svg class="gem" viewBox="0 0 100 100">
      <polygon points="28,15 72,15 92,38 50,88 8,38" fill="#6d28d9" stroke="#e5c158" stroke-width="4"/>
      <polygon points="28,15 50,38 8,38" fill="#8b5cf6" stroke="#e5c158" stroke-width="2"/>
      <polygon points="72,15 92,38 50,38" fill="#5b21b6" stroke="#e5c158" stroke-width="2"/>
      <polygon points="28,15 72,15 50,38" fill="#a78bfa" stroke="#e5c158" stroke-width="2"/>
      <polygon points="8,38 50,38 50,88" fill="#7c3aed" stroke="#e5c158" stroke-width="2"/>
      <polygon points="92,38 50,38 50,88" fill="#4c1d95" stroke="#e5c158" stroke-width="2"/>
    </svg>
    <div class="title">LUXORA</div>
    <div class="year">2027</div>
    <p class="sub">Bienvenida a Luxora</p>
    {% if mensaje %}<p class="err">{{ mensaje }}</p>{% endif %}
    <form method="post">
      <label class="lbl">Número de celular</label>
      <div class="campo">
        <input name="celular" placeholder="Ingresá tu número" required>
      </div>
      <label class="lbl">Contraseña</label>
      <div class="campo">
        <input id="cIng" class="con-ojo" name="clave" type="password" placeholder="••••••••" required>
        <button type="button" class="ojo" onclick="const c=document.getElementById('cIng');c.type=c.type==='password'?'text':'password'">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/>
            <circle cx="12" cy="12" r="3"/>
          </svg>
        </button>
      </div>
      <button type="submit" name="accion" value="ingreso" class="btn">INICIAR SESIÓN</button>
      <a class="forgot" href="/recuperar">¿Olvidaste tu contraseña?</a>
      <hr>
      <button type="submit" name="accion" value="registro" class="crear">Crear cuenta</button>
    </form>
  </div>
</body>
</html>""", mensaje=mensaje)
        return db.execute("SELECT * FROM usuarios WHERE id = ?", (uid,)).fetchone()
@app.route("/")
def inicio():
    if "uid" in session:
        return redirect(url_for("principal"))
    return redirect(url_for("acceso"))

@app.route("/acceso", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def acceso():
    error = ""
    if request.method == "POST":
        celular = request.form.get("celular", "").strip()
        clave = request.form.get("clave", "")
        with get_db() as db:
            u = db.execute("SELECT * FROM usuarios WHERE celular = ?", (celular,)).fetchone()
        if u and u["clave_hash"] and check_password_hash(u["clave_hash"], clave):
            session["uid"] = u["id"]
            return redirect(url_for("principal"))
        error = "Celular o contraseña incorrectos."
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LUXORA 2027 - Ingreso</title>
    <style>*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;display:flex;justify-content:center;align-items:center;background:#160F23;color:#fff;font-family:Arial,sans-serif;padding:18px}}.box{{background:#503477;border:1px solid rgba(224,195,255,.55);border-radius:22px;padding:28px 22px;width:100%;max-width:390px;text-align:center;box-shadow:0 0 28px rgba(168,118,224,.35)}}.gem{{font-size:50px;filter:drop-shadow(0 0 14px rgba(255,255,255,.85));margin-bottom:4px}}h1{{margin:0 0 18px;font-size:26px;letter-spacing:3px;color:#fff}}.campo{{position:relative;margin:11px 0}}input{{width:100%;padding:15px 16px;border-radius:14px;background:rgba(22,15,35,.68);color:#fff;border:1px solid #c99eff;font-size:16px;outline:none}}input::placeholder{{color:#e5d4ff}}input:focus{{border-color:#fff;box-shadow:0 0 10px rgba(224,195,255,.5)}}.con-ojo{{padding-right:52px}}.ojo{{position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:0;color:#fff;padding:8px;cursor:pointer;display:flex;align-items:center}}.btn{{width:100%;padding:15px;margin-top:10px;border:0;border-radius:14px;background:linear-gradient(135deg,#9b5de5,#c77dff);color:#fff;font-size:17px;font-weight:bold;cursor:pointer;box-shadow:0 4px 16px rgba(199,125,255,.4)}}.links{{margin-top:18px;display:flex;flex-direction:column;gap:12px;font-size:15px}}a{{color:#fff;text-decoration:underline}}.err{{color:#ffd1d1;font-size:14px;font-weight:bold;margin:0 0 10px}}</style></head><body><div class="box">
    <div class="gem">💎</div><h1>LUXORA 2027</h1>{f'<p class="err">{error}</p>' if error else ''}
    <form method="post"><div class="campo"><input name="celular" placeholder="Número de celular" required></div>
    <div class="campo"><input id="cIng" class="con-ojo" name="clave" type="password" placeholder="Contraseña" required><button type="button" class="ojo" onclick="ver('cIng')" aria-label="Mostrar contraseña"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
    <button type="submit" class="btn">Ingresar</button></form>
    <div class="links"><a href="/registro">Crear cuenta nueva</a><a href="/recuperar">Olvidé mi clave</a></div></div>
            r<script>function ver(id){{const i=document.getElementById(id);i.type=i.type==='password'?'text':'password';}}</script></body></html>"""
@app.route("/registro", methods=["GET", "POST"])
def registro():
    error = ""
    ref = request.args.get("ref", "")
    if request.method == "POST":
        celular = request.form.get("celular", "").strip()
        clave = request.form.get("clave", "")
        clave2 = request.form.get("clave2", "")
        ref = request.form.get("ref", "").strip()
        if len(celular) < 6 or len(clave) < 4:
            error = "Ingresá un celular válido y clave de al menos 4 caracteres."
        elif clave != clave2:
            error = "Las contraseñas no coinciden."
        else:
            try:
                with get_db() as db:
                    cur = db.execute("INSERT INTO usuarios (celular, clave_hash, saldo, referido_por) VALUES (?, ?, 0, ?)", (celular, generate_password_hash(clave), ref))
                    session["uid"] = cur.lastrowid
                return redirect(url_for("principal"))
            except sqlite3.IntegrityError:
                error = "Ese número de celular ya está registrado."
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LUXORA 2027 - Registro</title>
    <style>*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;display:flex;justify-content:center;align-items:center;background:#160F23;color:#fff;font-family:Arial,sans-serif;padding:18px}}.box{{background:#503477;border:1px solid rgba(224,195,255,.55);border-radius:22px;padding:28px 22px;width:100%;max-width:390px;text-align:center;box-shadow:0 0 28px rgba(168,118,224,.35)}}.gem{{font-size:50px;filter:drop-shadow(0 0 14px rgba(255,255,255,.85));margin-bottom:4px}}h1{{margin:0 0 18px;font-size:23px;letter-spacing:2px;color:#fff}}.campo{{position:relative;margin:11px 0}}input{{width:100%;padding:15px 16px;border-radius:14px;background:rgba(22,15,35,.68);color:#fff;border:1px solid #c99eff;font-size:16px;outline:none}}input::placeholder{{color:#e5d4ff}}input:focus{{border-color:#fff;box-shadow:0 0 10px rgba(224,195,255,.5)}}.con-ojo{{padding-right:52px}}.ojo{{position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:0;color:#fff;padding:8px;cursor:pointer;display:flex;align-items:center}}.btn{{width:100%;padding:15px;margin-top:10px;border:0;border-radius:14px;background:linear-gradient(135deg,#9b5de5,#c77dff);color:#fff;font-size:17px;font-weight:bold;cursor:pointer;box-shadow:0 4px 16px rgba(199,125,255,.4)}}.links{{margin-top:18px;font-size:15px}}a{{color:#d4af37;text-decoration:underline}}.err{{color:#ffd1d1;font-size:14px;font-weight:bold;margin:0 0 10px}}</style></head><body><div class="box">
    <div class="gem">💎</div><h1>Bienvenido a LUXORA 2027</h1>{f'<p class="err">{error}</p>' if error else ''}
    <form method="post"><input type="hidden" name="ref" value="{ref}">
    <div class="campo"><input name="celular" placeholder="Número de celular" required></div>
    <div class="campo"><input id="cReg1" class="con-ojo" name="clave" type="password" placeholder="Contraseña" required><button type="button" class="ojo" onclick="ver('cReg1')" aria-label="Mostrar contraseña"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
    <div class="campo"><input id="cReg2" class="con-ojo" name="clave2" type="password" placeholder="Repetir contraseña" required><button type="button" class="ojo" onclick="ver('cReg2')" aria-label="Mostrar repetir contraseña"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12 Q12 -2 22 12 Q12 26 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
    <button type="submit" class="btn">Registrarme</button></form>
    <div class="links"><a href="/acceso">Volver a iniciar sesión</a></div></div>
    <script>function ver(id){{const i=document.getElementById(id);i.type=i.type==='password'?'text':'password';}}</script></body></html>"""
@app.route("/salir", methods=["POST", "GET"])
def salir():
    session.clear()
    return redirect(url_for("acceso"))

@app.route("/principal")
def principal():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    saldo_txt = f"{int(u['saldo']):,}".replace(",", ".")
    return render_template("principal.html", uid=u["id"], saldo=saldo_txt, usuario=u)

@app.route("/api/adquirir", methods=["POST"])
def api_adquirir():
    u = usuario_actual()
    if not u:
        return jsonify({"error": "Sesión expirada. Volvé a iniciar sesión."}), 401
    data = request.get_json(silent=True) or {}
    nombre = (data.get("nombre") or data.get("joya") or "").strip().lower()
    item = next((x for x in CATALOGO if x["nombre"].lower() == nombre), None)
    if not item:
        return jsonify({"error": "Joya no encontrada."}), 404
    if not item["ok"]:
     return jsonify({"error": "Esta joya estará disponible próximamente."}), 400
    with get_db() as db:
        activas = db.execute("SELECT COUNT(*) FROM compras_joyas WHERE usuario_id = ? AND joya = ? AND dias_cobrados < dias", (u["id"], item["nombre"])).fetchone()[0]
        if activas >= item["max"]:
            return jsonify({"error": f"Alcanzaste el máximo permitido ({item['max']}) para {item['nombre']}."}), 400
        if u["saldo"] < item["precio"]:
            return jsonify({"error": f"Saldo insuficiente. Necesitás ${item['precio']:,} y tenés ${int(u['saldo']):,}."}), 400
        ahora = int(time.time())
        db.execute("UPDATE usuarios SET saldo = saldo - ? WHERE id = ?", (item["precio"], u["id"]))
        db.execute("INSERT INTO compras_joyas (usuario_id, joya, precio, diario, dias, creado_ts, ultimo_pago_ts) VALUES (?, ?, ?, ?, ?, ?, ?)", (u["id"], item["nombre"], item["precio"], item["diario"], item["dias"], ahora, ahora))
        db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Compra de joya', ?, 'Aprobado', ?)", (u["id"], -item["precio"], item["nombre"]))
    return jsonify({"mensaje": f"¡{item['nombre']} adquirida con éxito!"})
@app.route("/api/coleccion")
def api_coleccion():
    u = usuario_actual()
    if not u:
        return jsonify({"error": "No autorizado"}), 401
    with get_db() as db:
        filas = db.execute("SELECT * FROM compras_joyas WHERE usuario_id = ? ORDER BY id DESC", (u["id"],)).fetchall()
    joyas_txt, importes, fechas, detalle = [], [], [], []
    for f in filas:
        joyas_txt.append(f["joya"])
        importes.append(f["precio"])
        fechas.append(f["fecha"])
        pct = (f["dias_cobrados"] / f["dias"] * 100) if f["dias"] else 0
        fin_ts = (f["creado_ts"] or 0) + f["dias"] * 86400
        detalle.append({"nombre": f["joya"], "dias_pasados": f["dias_cobrados"], "dias_totales": f["dias"], "dias_restantes": max(0, f["dias"] - f["dias_cobrados"]), "diario": f["diario"], "cobrado": f["dias_cobrados"] * f["diario"], "progreso": pct, "fin_ts": fin_ts})
    return jsonify({"saldo": f"{int(u['saldo']):,}".replace(",", "."), "joyas": joyas_txt, "importes": importes, "fechas": fechas, "detalle": detalle})

@app.route("/api/sorteos-demo/<int:tablero>", methods=["GET", "POST"])
def api_sorteos_demo(tablero):
    u = usuario_actual()
    if not u:
        return jsonify({"error": "No autorizado"}), 401
    with get_db() as db:
        if request.method == "POST":
            num = int((request.get_json(silent=True) or {}).get("numero", 0))
            if 1 <= num <= 50:
                try:
                    db.execute("INSERT INTO sorteos_demo (tablero, numero, usuario_id, estado) VALUES (?, ?, ?, 'pendiente')", (tablero, num, u["id"]))
                except sqlite3.IntegrityError:
                    return jsonify({"error": "Número ocupado"}), 400
        filas = db.execute("SELECT numero, estado FROM sorteos_demo WHERE tablero = ?", (tablero,)).fetchall()
    return jsonify({"ocupados": [f["numero"] for f in filas], "estados": {str(f["numero"]): f["estado"] for f in filas}})

@app.route("/recarga", methods=["GET", "POST"])
def recarga():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    with get_db() as db:
        cuenta = db.execute("SELECT * FROM config_pago WHERE id = 1").fetchone()
    return render_template("recarga_demo.html", cuenta=cuenta, usuario=u)
@app.route("/checkin", methods=["GET", "POST"])
def checkin():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    hoy = date.today().isoformat()
    premio = 500
    msg = ""
    ya_cobro = (u["ultimo_checkin"] == hoy)
    if request.method == "POST" and not ya_cobro:
        with get_db() as db:
            db.execute("UPDATE usuarios SET saldo = saldo + ?, ultimo_checkin = ? WHERE id = ?", (premio, hoy, u["id"]))
            db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Check-in diario', ?, 'Aprobado', ?)", (u["id"], premio, hoy))
        ya_cobro = True
        msg = f"¡Sumaste ${premio} a tu saldo por el check-in
@app.route("/checkin", methods=["GET", "POST"])
def checkin():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    hoy = date.today().isoformat()
    premio = 500
    msg = ""
    ya_cobro = (u["ultimo_checkin"] == hoy)
    if request.method == "POST" and not ya_cobro:
        with get_db() as db:
            db.execute("UPDATE usuarios SET saldo = saldo + ?, ultimo_checkin = ? WHERE id = ?", (premio, hoy, u["id"]))
            db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Check-in diario', ?, 'Aprobado', ?)", (u["id"], premio, hoy))
        ya_cobro = True
        msg = f"¡Sumaste ${premio} a tu saldo por el check-in de hoy!"
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Check-in LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}
    button{{background:#895cff;color:#fff;border:0;border-radius:12px;padding:14px 20px;font-size:16px;font-weight:bold;width:100%;cursor:pointer}}button:disabled{{opacity:.5}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2> Check-in Diario</h2><p>Recompensa diaria: <b>${premio}</b></p><p style="color:#4ade80">{msg}</p>
    <form method="post"><button type="submit">Reclamar $500 ahora</button></form>
<a href="/principal">Volver al inicio</a></div></body></html>"""
@app.route("/retiro-demo", methods=["GET", "POST"])
def retiro_demo():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    msg = ""
    if request.method == "POST":
        monto = float(request.form.get("monto", 0) or 0)
        alias = request.form.get("alias", "").strip()
        if monto < 2000:
            msg = "El monto mínimo de retiro es $2.000."
        elif monto > u["saldo"]:
            msg = "Saldo insuficiente."
        elif not alias:
            msg = "Ingresá tu Alias o CBU."
        else:
            with get_db() as db:
                db.execute("UPDATE usuarios SET saldo = saldo - ? WHERE id = ?", (monto, u["id"]))
                db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Retiro', ?, 'En revisión', ?)", (u["id"], -monto, f"Alias/CBU: {alias}"))
            msg = "Solicitud de retiro enviada (En revisión)."
            u = usuario_actual()
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Retiro LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}
    input,button{{width:100%;padding:12px;margin:8px 0;border-radius:10px;box-sizing:border-box}}input{{background:#140d21;color:#fff;border:1px solid #69518b}}
    button{{background:#7650aa;color:#fff;border:0;font-weight:bold}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2> Solicitar Retiro</h2><p>Saldo disponible: <b>${int(u['saldo']):,}</b></p><p style="color:#fbbf24">{msg}</p>
    <form method="post"><input name="monto" type="number" placeholder="Monto a retirar (mín. 2000)" required><input name="alias" placeholder="Tu Alias o CBU/CVU" required>
    <button type="submit">Confirmar retiro</button></form><a href="/principal">← Volver al inicio</a></div></body></html>'''
@app.route("/bono", methods=["GET", "POST"])
def bono():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    msg = ""
    if request.method == "POST":
        cod = request.form.get("codigo", "").strip().upper()
        if cod == "LUXORA2027":
            with get_db() as db:
                ya = db.execute("SELECT 1 FROM movimientos WHERE usuario_id = ? AND tipo = 'Bono' AND detalle = ?", (u["id"], cod)).fetchone()
                if ya:
                    msg = "Ya canjeaste este código."
                else:
                    db.execute("UPDATE usuarios SET saldo = saldo + 1000 WHERE id = ?", (u["id"],))
                    db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Bono', 1000, 'Aprobado', ?)", (u["id"], cod))
                    msg = "¡Bono de $1.000 acreditado!"
        else:
            msg = "Código inválido o vencido."
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bono LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}
    input,button{{width:100%;padding:12px;margin:8px 0;border-radius:10px;box-sizing:border-box}}input{{background:#140d21;color:#fff;border:1px solid #69518b}}
    button{{background:#6951c5;color:#fff;border:0;font-weight:bold}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2> Canjear Bono</h2><p style="color:#4ade80">{msg}</p>
    <form method="post"><input name="codigo" placeholder="Ingresá tu código de regalo" required><button type="submit">Canjear</button></form>
    <a href="/principal">← Volver al inicio</a></div></body></html>'''

@app.route("/historial")
def historial():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    with get_db() as db:
        movs = db.execute("SELECT * FROM movimientos WHERE usuario_id = ? ORDER BY id DESC LIMIT 50", (u["id"],)).fetchall()
    filas = "".join(
        f"<div style='background:#281b3e;border:1px solid #582491;border-radius:10px;padding:10px;margin:8px 0;text-align:left'>"
        f"<b>{m['tipo']}</b> ({m['estado']})<br>Monto: <b>${int(m['monto']):,}</b> · <small>{m['detalle']}</small><br><small style='color:#bbb'>{m['fecha']}</small></div>"
        for m in movs
    ) or "<p>Sin movimientos todavía.</p>"
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Historial LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:20px}}.wrap{{max-width:420px;margin:auto}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="wrap"><h2> Mi Historial</h2>{filas}<a href="/principal"> Volver al inicio</a></div></body></html>"""

@app.route("/panel")
def panel():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    with get_db() as db:
        refs = db.execute("SELECT COUNT(*) FROM usuarios WHERE referido_por = ?", (str(u["id"]),)).fetchone()[0]
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mi Perfil LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:20px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:20px;max-width:380px;margin:auto}}
    a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2> Mi Perfil</h2><p>ID Usuario: <b>#{u['id']}</b></p><p>Celular: <b>{u['celular']}</b></p>
    <p>Saldo: <b>${int(u['saldo']):,}</b></p><p>Invitados registrados: <b>{refs}</b></p><a href="/principal"> Volver al inicio</a></div></body></html>"""
@app.route("/recuperar", methods=["GET", "POST"])
def recuperar():
    mensaje = ""
    if request.method == "POST":
        celular = request.form.get("celular", "").strip()
        codigo = request.form.get("codigo", "").strip()
        clave = request.form.get("clave", "")
        mensaje = "Datos inválidos o código vencido."
        if len(celular) >= 6 and 4 <= len(clave) <= 64:
            with get_db() as db:
                fila = db.execute("SELECT codigo_hash, vence FROM recuperacion WHERE celular = ?", (celular,)).fetchone()
                if fila and fila["vence"] > time.time() and check_password_hash(fila["codigo_hash"], codigo):
                    db.execute("UPDATE usuarios SET clave_hash = ? WHERE celular = ?", (generate_password_hash(clave), celular))
                    db.execute("DELETE FROM recuperacion WHERE celular = ?", (celular,))
                    mensaje = "Contraseña actualizada. Ya podés iniciar sesión."
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Recuperar clave</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}
    input,button{{width:100%;padding:12px;margin:8px 0;border-radius:10px;box-sizing:border-box}}input{{background:#140d21;color:#fff;border:1px solid #69518b}}
    button{{background:#7650aa;color:#fff;border:0;font-weight:bold}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2>🔑 Recuperar Contraseña</h2><p style="color:#fbbf24">{mensaje}</p>
    <form method="post"><input name="celular" placeholder="Tu celular" required><input name="codigo" placeholder="Código de recuperación" required>
    <input name="clave" type="password" placeholder="Nueva contraseña" required><button type="submit">Cambiar clave</button></form>
    <a href="/acceso"> Volver al acceso</a></div></body></html>"""

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST" and request.form.get("clave_admin"):
        if request.form.get("clave_admin") == ADMIN_CLAVE:
            session["es_admin"] = True
    if not session.get("es_admin"):
        return """<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Admin LUXORA</title>
        <style>body{background:#120621;color:#fff;font-family:Arial;display:flex;justify-content:center;align-items:center;height:100vh}
        form{background:#240e3d;padding:24px;border-radius:16px;border:1px solid #d4af37;text-align:center}input,button{padding:12px;margin:8px 0;width:100%;border-radius:8px;box-sizing:border-box}</style></head>
        <body><form method="post"><h3>🔐 Panel Admin</h3><input name="clave_admin" type="password" placeholder="Clave de administrador"><button type="submit">Entrar</button></form></body></html>"""

    msg = ""
    with get_db() as db:
        if request.method == "POST":
            accion = request.form.get("accion")
            if accion == "cuenta":
                db.execute("UPDATE config_pago SET alias = ?, cbu = ?, titular = ? WHERE id = 1", (request.form.get("alias", ""), request.form.get("cbu", ""), request.form.get("titular", "")))
                msg = "Datos de pago actualizados."
            elif accion == "acreditar":
                uid = int(request.form.get("uid", 0))
                monto = float(request.form.get("monto", 0))
                if uid and monto > 0:
                    db.execute("UPDATE usuarios SET saldo = saldo + ? WHERE id = ?", (monto, uid))
                    db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Recarga aprobada', ?, 'Aprobado', 'Acreditado por Admin')", (uid, monto))
                    msg = f"Se acreditaron ${int(monto):,} al usuario #{uid}."
            elif accion == "retiro_ok":
                mid = int(request.form.get("mid", 0))
                db.execute("UPDATE movimientos SET estado = 'Aprobado' WHERE id = ?", (mid,))
                msg = "Retiro marcado como aprobado."
        cuenta = db.execute("SELECT * FROM config_pago WHERE id = 1").fetchone()
        usuarios = db.execute("SELECT id, celular, nombre, saldo FROM usuarios ORDER BY id DESC LIMIT 30").fetchall()
        retiros = db.execute("SELECT * FROM movimientos WHERE tipo = 'Retiro' AND estado = 'En revisión' ORDER BY id DESC").fetchall()

    lista_u = "".join(f"<li>#{u['id']} · {u['celular']} ({u['nombre']}) — Saldo: <b>${int(u['saldo']):,}</b></li>" for u in usuarios)
    lista_r = "".join(
        f"<div style='background:#170829;padding:10px;margin:6px 0;border-radius:8px'>Usuario #{r['usuario_id']} · <b>${int(abs(r['monto'])):,}</b> ({r['detalle']}) "
        f"<form method='post' style='display:inline'><input type='hidden' name='accion' value='retiro_ok'><input type='hidden' name='mid' value='{r['id']}'><button type='submit'>Aprobar</button></form></div>"
        for r in retiros
    ) or "<p>No hay retiros pendientes.</p>"

    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Admin LUXORA</title>
    <style>body{{background:#120621;color:#fff;font-family:Arial;padding:16px}}.box{{background:#240e3d;border:1px solid #d4af37;border-radius:14px;padding:16px;margin-bottom:16px}}
    input,button{{padding:10px;margin:5px 0;border-radius:8px;width:100%;box-sizing:border-box}}button{{background:#d4af37;color:#120621;font-weight:bold;border:0}}</style></head>
    <body><h2>👑 Panel Administrador LUXORA</h2><p style="color:#4ade80">{msg}</p>
    <div class="box"><h3>💳 Datos de Cobro (Recargas)</h3><form method="post"><input type="hidden" name="accion" value="cuenta">
    <input name="alias" value="{cuenta['alias']}" placeholder="Alias"><input name="cbu" value="{cuenta['cbu']}" placeholder="CBU / CVU">
    <input name="titular" value="{cuenta['titular']}" placeholder="Titular"><button type="submit">Guardar datos</button></form></div>
    <div class="box"><h3>➕ Acreditar Saldo / Recarga a Usuario</h3><form method="post"><input type="hidden" name="accion" value="acreditar">
    <input name="uid" type="number" placeholder="ID del usuario (ej: 1)" required><input name="monto" type="number" placeholder="Monto a acreditar" required>
    <button type="submit">Acreditar saldo</button></form></div>
    <div class="box"><h3>💸 Retiros Pendientes</h3>{lista_r}</div>
    <div class="box"><h3>👥 Últimos Usuarios</h3><ul>{lista_u}</ul></div></body></html>"""

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
    
              
