import os
import time
import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session,jsonify 
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__) 
app.config["PROPAGATE_EXCEPTIONS"] = True
app.secret_key = os.environ.get("SECRET_KEY", "luxora_2027_clave_super_segura")
DB_PATH = "/var/data/usuarios-demo.db"
ADMIN_CLAVE = os.environ.get("ADMIN_CLAVE", "luxora2027")

CATALOGO = [
    {"nombre": "Amatista", "precio": 10000, "diario": 3800, "dias": 5, "total": 19000, "max": 1, "ok": True},
    {"nombre": "Rubí", "precio": 20000, "diario": 6000, "dias": 5, "total": 30000, "max": 1, "ok": True},
    {"nombre": "Esmeralda", "precio": 30000, "diario": 4300, "dias": 10, "total": 43000, "max": 1, "ok": True},
    {"nombre": "Zafiro", "precio": 50000, "diario": 6500, "dias": 10, "total": 65000, "max": 2, "ok": True},
    {"nombre": "Topacio", "precio": 80000, "diario": 10000, "dias": 10, "total": 100000, "max": 2, "ok": False},
    {"nombre": "Aguamarina", "precio": 120000, "diario": 11000, "dias": 15, "total": 165000, "max": 3, "ok": False},
    {"nombre": "Granate", "precio": 150000, "diario": 14000, "dias": 15, "total": 210000, "max": 3, "ok": False},
    {"nombre": "Ópalo", "precio": 180000, "diario": 12500, "dias": 20, "total": 250000, "max": 3, "ok": False},
    {"nombre": "Turmalina", "precio": 220000, "diario": 15000, "dias": 20, "total": 300000, "max": 3, "ok": False},
    {"nombre": "Tanzanita", "precio": 250000, "diario": 12000, "dias": 30, "total": 360000, "max": 3, "ok": False},
    {"nombre": "Diamante blanco", "precio": 300000, "diario": 15000, "dias": 30, "total": 450000, "max": 1, "ok": False},
    {"nombre": "Diamante rosa", "precio": 350000, "diario": 14000, "dias": 40, "total": 560000, "max": 1, "ok": False},
    {"nombre": "Diamante azul", "precio": 400000, "diario": 16000, "dias": 50, "total": 800000, "max": 1, "ok": False},
    {"nombre": "Diamante negro", "precio": 500000, "diario": 18000, "dias": 50, "total": 900000, "max": 1, "ok": False},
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
            id INTEGER PRIMARY KEY CHECK (id = 1),
            alias TEXT DEFAULT '',
            cbu TEXT DEFAULT '',
            titular TEXT DEFAULT ''
        );
        INSERT OR IGNORE INTO config_pago (id, alias, cbu, titular) VALUES (1, '', '', '');
        CREATE TABLE IF NOT EXISTS sorteos_demo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tablero INTEGER,
            numero INTEGER,
            usuario_id INTEGER,
            estado TEXT DEFAULT 'pendiente',
            UNIQUE(tablero, numero)
        );
        CREATE TABLE IF NOT EXISTS recuperacion (
            celular TEXT PRIMARY KEY,
            codigo_hash TEXT,
            vence INTEGER
        );
        """)

init_db()

def usuario_actual():
    uid = session.get("uid")
    if not uid:
        return None
    with get_db() as db:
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
    <script>function ver(id){{const i=document.getElementById(id);i.type=i.type==='password'?'text':'password';}}</script></body></html>"""
@app.route("/registro", methods=["GET", "POST"])
def registro():
    error = ""
    ref = request.args.get("ref", "")
    if request.method == "POST":
        celular = request.form.get("celular", "").strip()
        clave = request.form.get("clave", "")
        clave2 = request.form.get("clave2", "")
        ref = request.form.get("ref", "").strip() or ref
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
    ahora = int(time.time())
    with get_db() as db:
        filas = db.execute("SELECT * FROM compras_joyas WHERE usuario_id = ?", (u["id"],)).fetchall()
        for f in filas:
            pend = f["dias"] - f["dias_cobrados"]
            if pend > 0:
                base_ts = f["ultimo_pago_ts"] or f["creado_ts"] or ahora
                pasados = int((ahora - base_ts) // 86400)
                if pasados > 0:
                    pagar = min(pend, pasados)
                    monto = pagar * f["diario"]
                    nuevo_ts = base_ts + (pagar * 86400)
                    db.execute("UPDATE compras_joyas SET dias_cobrados = dias_cobrados + ?, ultimo_pago_ts = ? WHERE id = ?", (pagar, nuevo_ts, f["id"]))
                    db.execute("UPDATE usuarios SET saldo = saldo + ? WHERE id = ?", (monto, u["id"]))
                    db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Ganancia diaria', ?, 'Aprobado', ?)", (u["id"], monto, f"{f['joya']} ({pagar}d)"))
        u = db.execute("SELECT * FROM usuarios WHERE id = ?", (u["id"],)).fetchone()
    saldo_txt = f"{int(u['saldo']):,}".replace(",", ".")
    activos = db.execute(
            "SELECT COUNT(DISTINCT u2.id) FROM usuarios u2 JOIN compras_joyas cj ON cj.usuario_id = u2.id WHERE u2.referido_por = ? OR u2.referido_por = ?",
            (str(u["id"]), u["celular"] or "")
        ).fetchone()[0]
    return render_template("principal.html", uid=u["id"], saldo=saldo_txt, cel=u["celular"], nombre=u["nombre"], activos=activos)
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
            if item["precio"] >= 20000:
                activos = db.execute(
                    "SELECT COUNT(DISTINCT u2.id) FROM usuarios u2 JOIN compras_joyas c ON c.usuario_id = u2.id WHERE u2.referido_por = ? OR u2.referido_por = ?",
                    (str(u["id"]), u["celular"] or "")
                ).fetchone()[0]
                if activos < 2:
                   return jsonify({"error": f"Necesitás 2 invitados activos para comprar esta joya (tenés {activos})."})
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
    ahora = int(time.time())
    with get_db() as db:
        filas = db.execute("SELECT * FROM compras_joyas WHERE usuario_id = ? ORDER BY id DESC", (u["id"],)).fetchall()
        for f in filas:
            pend = f["dias"] - f["dias_cobrados"]
            if pend > 0:
                base_ts = f["ultimo_pago_ts"] or f["creado_ts"] or ahora
                pasados = int((ahora - base_ts) // 86400)
                if pasados > 0:
                    pagar = min(pend, pasados)
                    monto = pagar * f["diario"]
                    nuevo_ts = base_ts + (pagar * 86400)
                    db.execute("UPDATE compras_joyas SET dias_cobrados = dias_cobrados + ?, ultimo_pago_ts = ? WHERE id = ?", (pagar, nuevo_ts, f["id"]))
                    db.execute("UPDATE usuarios SET saldo = saldo + ? WHERE id = ?", (monto, u["id"]))
                    db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Ganancia diaria', ?, 'Aprobado', ?)", (u["id"], monto, f"{f['joya']} ({pagar}d)"))
        u = db.execute("SELECT * FROM usuarios WHERE id = ?", (u["id"],)).fetchone()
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
    mensaje = ""
    with get_db() as db:
        if request.method == "POST":
            importe = float(request.form.get("importe", 0) or 0)
            if importe >= 0:
                db.execute(
                    "INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Recarga', ?, 'En revisión', 'Comprobante adjunto')",
                    (u["id"], importe),
                )
                mensaje = "Comprobante enviado correctamente. Queda en revisión."
        cuenta = db.execute("SELECT * FROM config_pago WHERE id = 1").fetchone()
        pendiente = db.execute(
            "SELECT 1 FROM movimientos WHERE usuario_id = ? AND tipo = 'Recarga' AND estado = 'En revisión'",
            (u["id"],),
        ).fetchone()
    alias = cuenta["alias"] if cuenta and cuenta["alias"] else "No configurado"
    cbu = cuenta["cbu"] if cuenta and cuenta["cbu"] else "No configurado"
    titular = cuenta["titular"] if cuenta and cuenta["titular"] else "No configurado"
    return render_template(
        "recarga_demo.html",
        alias=alias,
        cbu=cbu,
        titular=titular,
        mensaje=mensaje,
        pendiente=bool(pendiente),
        token="luxora",
        usuario=u,
    )
@app.route("/canjear", methods=["POST"])
def canjear():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    cod = request.form.get("codigo", "").strip().upper()
    with get_db() as db:
        promo = db.execute("SELECT * FROM codigos_promo WHERE codigo = ? AND activo = 1", (cod,)).fetchone()
        usado = db.execute("SELECT 1 FROM codigos_usados WHERE usuario_id = ? AND codigo = ?", (u["id"], cod)).fetchone()
        if promo and not usado:
            db.execute("INSERT INTO codigos_usados (usuario_id, codigo) VALUES (?, ?)", (u["id"], cod))
            db.execute("UPDATE usuarios SET saldo = saldo + ? WHERE id = ?", (promo["monto"], u["id"]))
            db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Recarga aprobada', ?, 'Aprobado', ?)", (u["id"], promo["monto"], f"Código {cod}"))
    return redirect(url_for("recarga"))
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
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}button{{background:#895cff;color:#fff;border:0;border-radius:12px;padding:14px 20px;font-size:16px;font-weight:bold;width:100%;cursor:pointer}}button:disabled{{opacity:.5}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2>Check-in Diario</h2><p>Recompensa diaria: <b>${premio}</b></p><p style="color:#4ade80">{msg}</p>
    <form method="post"><button type="submit" {'disabled' if ya_cobro else ''}>{'Ya cobrado hoy' if ya_cobro else f'Reclamar ${premio} ahora'}</button></form>
    <a href="/principal">Volver al inicio</a></div></body></html>"""
@app.route("/retiro-demo", methods=["GET", "POST"])
def retiro_demo():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    msg = ""
    with get_db() as db:
        inv = db.execute(
            "SELECT COUNT(*) FROM movimientos WHERE usuario_id=? AND tipo IN ('Compra', 'Compra de joya')",
            (u["id"],)
        ).fetchone()[0]
        bonos = db.execute(
            "SELECT COALESCE(SUM(monto),0) FROM movimientos WHERE usuario_id=? AND (detalle LIKE 'Código %' OR tipo='Check-in diario')",
            (u["id"],)
        ).fetchone()[0]
    retirable = max(0, u["saldo"] - bonos)

    if request.method == "POST":
        monto = float(request.form.get("monto", 0) or 0)
        alias = request.form.get("alias", "").strip()
        if inv == 0:
            msg = "Debes invertir en una joya para habilitar retiros."
        elif monto < 2000:
            msg = "El monto mínimo de retiro es $2.000."
        elif monto > retirable:
            msg = "Saldo retirable insuficiente."
        elif not alias:
            msg = "Ingresá tu Alias o CBU."
        else:
            comision = round(monto * 0.12)
            neto = round(monto - comision)
            cel_usuario = u["celular"] or f"ID {u['id']}"
            detalle = f"Usuario: {cel_usuario} | Alias/CBU: {alias} | Solicitud: ${int(monto):,} | Comisión 12%: -${int(comision):,} | A recibir: ${int(neto):,}"
            with get_db() as db:
                db.execute("UPDATE usuarios SET saldo = saldo - ? WHERE id = ?", (monto, u["id"]))
                db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Retiro', ?, 'Pendiente', ?)", (u["id"], monto, detalle))
            msg = f"Solicitud enviada. A recibir: ${neto:,}"
            u = usuario_actual()
            retirable = max(0, retirable - monto)
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Retiro LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}input,button{{width:100%;padding:12px;margin:8px 0;border-radius:10px;box-sizing:border-box}}input{{background:#140d21;color:#fff;border:1px solid #69518b}}button{{background:#7650aa;color:#fff;border:0;font-weight:bold;cursor:pointer}}.resumen{{background:#140d21;border:1px solid #8956dc;border-radius:10px;padding:12px;margin:10px 0;font-size:14px;text-align:left;line-height:1.6}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2>Solicitar Retiro</h2>
    <p>Saldo disponible: <b>${int(retirable):,}</b></p><p style="color:#fbbf24">{msg}</p>
    <form method="post">
    <input id="inpMonto" name="monto" type="number" min="2000" placeholder="Monto a retirar (mín. $2.000)" oninput="calcRetiro()" required>
    <div class="resumen">
      <div>Monto solicitado: <b id="rSol">$0</b></div>
      <div>Comisión (12%): <b id="rCom" style="color:#f87171">-$0</b></div>
      <div style="border-top:1px solid #69518b;margin-top:6px;padding-top:6px;color:#4ade80">Total a recibir: <b id="rNeto">$0</b></div>
    </div>
    <input name="alias" placeholder="Tu Alias o CBU/CVU" required>
    <button type="submit">Confirmar retiro</button>
    </form><a href="/principal">Volver al inicio</a></div>
    <script>function calcRetiro(){{const m=Math.max(0,parseFloat(document.getElementById('inpMonto').value)||0);const c=Math.round(m*0.12);const n=Math.max(0,Math.round(m-c));document.getElementById('rSol').innerText='$'+m.toLocaleString('es-AR');document.getElementById('rCom').innerText='-$'+c.toLocaleString('es-AR');document.getElementById('rNeto').innerText='$'+n.toLocaleString('es-AR');}}</script></body></html>"""

@app.route("/bono", methods=["GET", "POST"])
def bono():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    msg = ""
    if request.method == "POST":
       cod = request.form.get("codigo", "").strip().upper()
       with get_db() as db:
          db.execute("CREATE TABLE IF NOT EXISTS codigos_promo (id INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT UNIQUE, monto REAL, activo INTEGER DEFAULT 1)")
          db.execute("CREATE TABLE IF NOT EXISTS codigos_usados (id INTEGER PRIMARY KEY AUTOINCREMENT, usuario_id INTEGER, codigo TEXT, UNIQUE(usuario_id, codigo))")
          promo = db.execute("SELECT * FROM codigos_promo WHERE codigo = ? AND activo = 1", (cod,)).fetchone()
          ya = db.execute("SELECT 1 FROM codigos_usados WHERE usuario_id = ? AND codigo = ?", (u["id"], cod)).fetchone()
          if not promo:
             msg = "Código inválido o vencido."
          elif ya:
             msg = "Ya canjeaste este código."
          else:
           db.execute("INSERT INTO codigos_usados (usuario_id, codigo) VALUES (?, ?)", (u["id"], cod))
           db.execute("UPDATE usuarios SET saldo = saldo + ? WHERE id = ?", (promo["monto"], u["id"]))
           db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Recarga aprobada', ?, 'Aprobado', ?)", (u["id"], promo["monto"], f"Código {cod}"))
           msg = f"¡Bono de ${int(promo['monto']):,} acreditado!"
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bono LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}input,button{{width:100%;padding:12px;margin:8px 0;border-radius:10px;box-sizing:border-box}}input{{background:#140d21;color:#fff;border:1px solid #69518b}}button{{background:#6951c5;color:#fff;border:0;font-weight:bold}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2>Canjear Bono</h2><p style="color:#4ade80">{msg}</p>
    <form method="post"><input name="codigo" placeholder="Ingresá tu código de regalo" required><button type="submit">Canjear</button></form>
    <a href="/principal">← Volver al inicio</a></div></body></html>"""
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
    <body><div class="wrap"><h2>Mi Historial</h2>{filas}<a href="/principal">← Volver al inicio</a></div></body></html>"""

@app.route("/panel")
def panel():
    u = usuario_actual()
    if not u:
        return redirect(url_for("acceso"))
    with get_db() as db:
        refs = db.execute("SELECT COUNT(*) FROM usuarios WHERE referido_por = ?", (str(u["id"]),)).fetchone()[0]
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mi Perfil LUXORA</title>
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:20px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:20px;max-width:380px;margin:auto}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2>Mi Perfil</h2><p>ID Usuario: <b>#{u['id']}</b></p><p>Celular: <b>{u['celular']}</b></p>
    <p>Saldo: <b>${int(u['saldo']):,}</b></p><p>Invitados registrados: <b>{refs}</b></p><a href="/principal">← Volver al inicio</a></div></body></html>"""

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
    <style>body{{background:#160f23;color:#fff;font-family:Arial;text-align:center;padding:24px}}.card{{background:#281b3e;border:1px solid #8956dc;border-radius:16px;padding:24px;max-width:380px;margin:auto}}input,button{{width:100%;padding:12px;margin:8px 0;border-radius:10px;box-sizing:border-box}}input{{background:#140d21;color:#fff;border:1px solid #69518b}}button{{background:#7650aa;color:#fff;border:0;font-weight:bold}}a{{color:#d9c5ff;display:block;margin-top:16px}}</style></head>
    <body><div class="card"><h2>🔑 Recuperar Contraseña</h2><p style="color:#fbbf24">{mensaje}</p>
    <form method="post"><input name="celular" placeholder="Tu celular" required><input name="codigo" placeholder="Código de recuperación" required>
    <input name="clave" type="password" placeholder="Nueva contraseña" required><button type="submit">Actualizar</button></form></div></body></html>"""
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST" and request.form.get("clave_admin"):
        if request.form.get("clave_admin") == ADMIN_CLAVE:
            session["es_admin"] = True
    if not session.get("es_admin"):
        return """<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Admin LUXORA</title>
        <style>body{background:#120621;color:#fff;font-family:Arial;display:flex;justify-content:center;align-items:center;height:100vh}form{background:#240e3d;padding:24px;border-radius:16px;border:1px solid #d4af37;text-align:center}input,button{padding:12px;margin:8px 0;width:100%;border-radius:8px;box-sizing:border-box}</style></head>
        <body><form method="post"><h3> Panel Admin</h3><input name="clave_admin" type="password" placeholder="Clave de administrador"><button type="submit">Entrar</button></form></body></html>"""

        msg = ""
        html =""
        retiros = list()
        recargas = list()
        sorteos = list()
        usuarios = list()
        with get_db() as db:
            if request.method == "POST":
                accion = request.form.get("accion")
            if accion == "cuenta":
                db.execute(
                    "INSERT OR REPLACE INTO config_pago (id, alias, cbu, titular) VALUES (1, ?, ?, ?)",
                    (
                        request.form.get("alias", "").strip(),
                        request.form.get("cbu", "").strip(),
                        request.form.get("titular", "").strip(),
                    ),
                )
                msg = "Datos de pago actualizados."
            elif accion == "acreditar":
                uid = int(request.form.get("uid", 0))
                monto = float(request.form.get("monto", 0))
                if uid and monto != 0:
                    db.execute("UPDATE usuarios SET saldo = saldo + ? WHERE id = ?", (monto, uid))
                    db.execute("INSERT INTO movimientos (usuario_id, tipo, monto, estado, detalle) VALUES (?, 'Recarga aprobada', ?, 'Aprobado', 'Acreditado por Admin')", (uid, monto))
                    msg = f"Se acreditaron ${int(monto):,} al usuario #{uid}."
            elif accion == "recarga_ok":
                mid = int(request.form.get("mid", 0))
                q = "SELECT usuario_id, monto FROM movimientos WHERE id=? AND estado='En revisión'"
                mov = db.execute(q, (mid,)).fetchone()
                if mov:
                    db.execute("UPDATE usuarios SET saldo=saldo+? WHERE id=?", (mov["monto"], mov["usuario_id"]))
                    db.execute("UPDATE movimientos SET estado='Aprobado' WHERE id=?", (mid,))
                    msg = f"Recarga aprobada: ${int(mov['monto']):,}"
            elif accion == "recarga_no":
                mid = int(request.form.get("mid", 0))
                db.execute("UPDATE movimientos SET estado='Rechazado' WHERE id=?", (mid,))
                msg = "Recarga rechazada."
            elif accion == "sorteo_ok":
                sid = int(request.form.get("sid", 0))
                db.execute("UPDATE sorteos_demo SET estado='aprobado' WHERE id=?", (sid,))
                msg = "Número aprobado."
            elif accion == "sorteo_no":
                sid = int(request.form.get("sid", 0))
                db.execute("DELETE FROM sorteos_demo WHERE id=?", (sid,))
                msg = "Número liberado."
            elif accion == "retiro_ok":
                mid = int(request.form.get("mid", 0))
                db.execute("UPDATE movimientos SET estado='Aprobado' WHERE id=?", (mid,))
                msg = "Retiro aprobado."
            elif accion == "crear_codigo":
                    cod = request.form.get("codigo", "").strip().upper()
                    mto = float(request.form.get("monto", 0) or 0)
                    if cod and mto > 0:
                        db.execute("CREATE TABLE IF NOT EXISTS codigos_promo (id INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT UNIQUE, monto REAL, activo INTEGER DEFAULT 1)")
                        db.execute("INSERT OR REPLACE INTO codigos_promo (codigo, monto, activo) VALUES (?, ?, 1)", (cod, mto))
                        msg = f"Código {cod} creado por ${int(mto):,}"
                

            cuenta = db.execute("SELECT * FROM config_pago WHERE id=1").fetchone()
            usuarios = db.execute(
            "SELECT u.*, "
            "(SELECT COUNT(*) FROM usuarios inv WHERE inv.referido_por=u.id) AS cant_invitados, "
            "(SELECT COUNT(*) FROM usuarios inv WHERE inv.referido_por=u.id AND EXISTS(SELECT 1 FROM movimientos m WHERE m.usuario_id=inv.id AND m.tipo='Compra')) AS inv_activos, "
            "(SELECT COUNT(*) FROM movimientos m WHERE m.usuario_id=u.id AND m.tipo='Recarga' AND m.estado='Aprobado') AS cant_recargas, "
            "(SELECT COALESCE(SUM(m.monto),0) FROM movimientos m WHERE m.usuario_id=u.id AND m.tipo='Recarga' AND m.estado='Aprobado') AS total_recargado, "
            "(SELECT COUNT(*) FROM movimientos m WHERE m.usuario_id=u.id AND m.tipo='Compra') AS cant_compras "
            "FROM usuarios u ORDER BY u.id DESC"
        ).fetchall()
        recargas = db.execute(
            "SELECT m.id, m.usuario_id, m.monto, m.detalle, u.celular FROM movimientos m "
            "LEFT JOIN usuarios u ON u.id=m.usuario_id "
  "WHERE m.tipo='Recarga' AND m.estado='En revisión'"
        ).fetchall()
        retiros = []
        historial_movs = db.execute(
            "SELECT m.id, m.usuario_id, m.tipo, m.monto, m.estado, m.detalle, u.celular FROM movimientos m "
            "LEFT JOIN usuarios u ON u.id=m.usuario_id "
            "ORDER BY m.id DESC"
        ).fetchall()
        sorteos = db.execute(
            "SELECT s.id, s.tablero, s.numero, s.usuario_id, u.celular FROM sorteos_demo s "
            "LEFT JOIN usuarios u ON u.id=s.usuario_id "
            "WHERE s.estado='pendiente' ORDER BY s.id DESC"
        ).fetchall()
        retiros = db.execute(
        "SELECT m.*, u.celular "
        "FROM movimientos m "
        "LEFT JOIN usuarios u ON u.id = m.usuario_id "
        "WHERE m.tipo='Retiro' AND m.estado='Pendiente' "
        "ORDER BY m.id DESC"
    ).fetchall()

        activos_totales = sum(1 for u in usuarios if u["cant_compras"] > 0)
        lista_u = "<input type='text' id='busc' onkeyup='filtrar()' placeholder='Buscar ID o celular...' style='width:100%;padding:8px;margin-bottom:10px;'>"
        for u in usuarios:
            estado_u = "🟢 ACTIVO" if u["cant_compras"] > 0 else "⚪ INACTIVO"
            ref = f"#{u['referido_por']}" if ("referido_por" in u.keys() and u["referido_por"]) else "Nadie"
            invs = [f"#{x['id']} ({x['celular']})" for x in usuarios if "referido_por" in x.keys() and str(x["referido_por"]) == str(u["id"])]
            lista_invs = ", ".join(invs) if invs else "Sin invitados"
            lista_u += (
            f"<div class='item u-card'><b>#{u['id']}</b> - {u['celular']} ({estado_u})<br>"
            f"Saldo: <b>${int(u['saldo']):,}</b> | Invitado por: {ref}<br>"
            f"Recargas: <b>{u['cant_recargas']}</b><br>"
            f"<button type='button' onclick=\"var d=document.getElementById('inv_{u['id']}');d.style.display=d.style.display=='none'?'block':'none'\" style='margin-top:5px;padding:4px 8px;background:#ffd700;color:#000;border:none;border-radius:4px;'>Ver Invitados ({len(invs)})</button>"
            f"<div id='inv_{u['id']}' style='display:none;margin-top:6px;padding:6px;background:#1a0d2e;border-radius:4px;font-size:12px;'>{lista_invs}</div></div>"
        )
        if not lista_u:
           lista_u = "<p>Sin usuarios</p>"
        lista_rec = ""
        for r in recargas:
        
            det = r["detalle"] or "Sin detalle"
            det_html = f"<a href='{det}' target='_blank' style='color:#f3d27a'>Ver comprobante</a>" if str(det).startswith(("http", "/")) else f"<span>{det}</span>"
            lista_rec += f"<div class='item'>Usuario #{r['usuario_id']} - <b>${int(r['monto']):,}</b><br>Comprobante: {det_html}"
            lista_rec += f"<form method='post'><input type='hidden' name='accion' value='recarga_ok'><input type='hidden' name='mid' value='{r['id']}'><button type='submit'>Aprobar recarga</button></form>"
            lista_rec += f"<form method='post'><input type='hidden' name='accion' value='recarga_no'><input type='hidden' name='mid' value='{r['id']}'><button type='submit' class='red'>Rechazar</button></form></div>"
        if not lista_rec:
            lista_rec = "<p>No hay recargas pendientes.</p>"

        lista_hist = ""
        for h in historial_movs:
            det = h["detalle"] or "-"
            det_html = f"<a href='{det}' target='_blank' style='color:#f3d27a'>Ver comprobante</a>" if str(det).startswith(("http", "/")) else str(det)
            lista_hist += f"<div class='item'><b>#{h['id']}</b> | Usuario #{h['usuario_id']} <br>{h['tipo']}: <b>${abs(int(h['monto'])):,}</b> ({h['estado']})<br>Detalle: {det_html}</div>"
        if not lista_hist:
           lista_hist = "<p>Sin movimientos registrados.</p>"

        lista_sor = ""
        for s in sorteos:
            lista_sor += f"<div class='item'>Tablero #{s['tablero']} - N° <b>{s['numero']}</b> - Usuario #{s['usuario_id']}"
            lista_sor += f"<form method='post'><input type='hidden' name='accion' value='sorteo_ok'><input type='hidden' name='sid' value='{s['id']}'><button type='submit'>Aprobar número</button></form>"
            lista_sor += f"<form method='post'><input type='hidden' name='accion' value='sorteo_no'><input type='hidden' name='sid' value='{s['id']}'><button type='submit' class='red'>Rechazar</button></form></div>"
        if not lista_sor:
         
            lista_sor = "<p>No hay números pendientes.</p>"

        retiros = []
    retiros_por_usuario = {}
    try: retiros
    except NameError: retiros = []
    for r in retiros:
        uid = r["usuario_id"]
        cel = r["celular"] or f"ID #{uid}"
        if uid not in retiros_por_usuario:
            retiros_por_usuario[uid] = {"cel": cel, "items": []}
        retiros_por_usuario[uid]["items"].append(r)

    lista_r = ""
    for uid, data in retiros_por_usuario.items():
        cant = len(data["items"])
        lista_r += (
            f"<div style='margin-bottom:8px;'>"
            f"<button type='button' style='width:100%; text-align:left; background:#1e293b; color:#fff; border:1px solid #475569; padding:10px; border-radius:6px; font-weight:bold;' "
            f"onclick=\"var d=document.getElementById('ret_{uid}'); d.style.display=(d.style.display==='none'?'block':'none');\">"
            f"📱 {data['cel']} (Usuario #{uid}) - {cant} retiro(s) ▾</button>"
            f"<div id='ret_{uid}' style='display:none; padding:8px; background:#0f172a; border:1px solid #334155; border-top:none; border-radius:0 0 6px 6px;'>"
        )
        for r in data["items"]:
            lista_r += (
                f"<div class='item' style='margin-bottom:8px; padding-bottom:8px; border-bottom:1px solid #1e293b;'>"
                f"<b>Retiro #{r['id']}</b><br>"
                f"<span style='font-size:13px; color:#cbd5e1;'>{r['detalle']}</span>"
                f"<form method='post' style='margin-top:6px;'>"
                f"<input type='hidden' name='accion' value='retiro_ok'>"
                f"<input type='hidden' name='mid' value='{r['id']}'>"
                f"<button type='submit'>Aprobar retiro</button>"
                f"</form></div>"
            )
        lista_r += "</div></div>"

    if not lista_r:
        lista_r = "<p>No hay retiros pendientes.</p>"

        css = "body{background:#120621;color:#fff;font-family:sans-serif;padding:16px}.box{background:#1f0d36;border:1px solid #d4af37;border-radius:14px;padding:16px;margin-bottom:16px}.item{border:1px solid #555;padding:8px;margin:6px 0;border-radius:8px;font-size:14px}input,button{padding:10px;margin:4px 0;border-radius:8px;width:100%;box-sizing:border-box}button{background:#d4af37;color:#120621;font-weight:bold;border:0}button.red{background:#b91c1c;color:#fff}"
        
        msg = ""
        html = f"<!DOCTYPE html><html lang='es'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Admin LUXORA</title><style>{css}</style></head><body>"
        html += f"<h2>Panel Administrador LUXORA</h2><p style='color:#4ade80'>{msg}</p>"
        html += f"<div class='box'><b>Resumen:</b> {len(usuarios)} registrados | 🟢 {activos_totales} activos | ⚪ {len(usuarios)-activos_totales} inactivos</div>"
        html += "<div class='box'><h3>Datos de Cobro (Recargas)</h3><form method='post'><input type='hidden' name='accion' value='cuenta'>"
        html += f"<input name='alias' value='{cuenta['alias']}' placeholder='Alias'><input name='cbu' value='{cuenta['cbu']}' placeholder='CBU / CVU'><input name='titular' value='{cuenta['titular']}' placeholder='Titular'><button type='submit'>Guardar datos</button></form></div>"
        html += f"<div class='box'><h3>Recargas Pendientes</h3>{lista_rec}</div>"
        html += f"<div class='box'><h3>Sorteos Pendientes</h3>{lista_sor}</div>"
        html += "<div class='box'><h3>Acreditar Saldo Manual</h3><form method='post'><input type='hidden' name='accion' value='acreditar'><input name='uid' type='text' placeholder='ID del usuario (ej: 1)' required><input name='monto' type='number' placeholder='Monto a acreditar' required><button type='submit'>Acreditar saldo</button></form></div>"
        html += "<div class='box'><h3>Crear Código de Regalo</h3>"
        html += "<form method='post'><input type='hidden' name='accion' value='crear_codigo'>"
        html += "<input name='codigo' placeholder='Ej: LUXORA2000' required>"
        html += "<input name='monto' type='number' placeholder='Monto $' required>"
        html += "<button type='submit'>Crear Código</button></form></div>"
        html += f"<div class='box'><h3>Retiros Pendientes</h3>{lista_r}</div>"
        html += f"<div class='box'><h3>Todos los Usuarios ({len(usuarios)})</h3>{lista_u}</div>"
        html += "<script>function filtrar(){let q=document.getElementById('busc').value.toLowerCase();document.querySelectorAll('.u-card').forEach(c=>c.style.display=c.innerText.toLowerCase().includes(q)?'block':'none');}</script>"
    return html    
@app.route("/admin_nuevo", methods=["GET", "POST"])
def admin_nuevo ():
    if request.args.get("clave") != ADMIN_CLAVE and session.get("ok_admin") != True:
        return "<form style='padding:30px;font-family:sans-serif'><h3>Acceso</h3><input name='clave' type='password' placeholder='Clave'><button>Entrar</button></form>"
    session["ok_admin"] = True
    msg = ""
    with get_db() as db:
        if request.method == "POST":
            ac = request.form.get("ac")
            mid = request.form.get("mid")
            uid = request.form.get("uid")
            monto = float(request.form.get("monto") or 0)
            if ac == "aprobar_rec":
                mov = db.execute("SELECT usuario_id, monto FROM movimientos WHERE id=? AND estado IN ('En revisión','Pendiente')", (mid,)).fetchone()
                if mov:
                    db.execute("UPDATE movimientos SET estado='Aprobado' WHERE id=?", (mid,))
                    db.execute("UPDATE usuarios SET saldo=saldo+? WHERE id=?", (mov["monto"], mov["usuario_id"]))
                    msg = "Recarga aprobada"
            elif ac == "rechazar_rec":
                db.execute("UPDATE movimientos SET estado='Rechazado' WHERE id=?", (mid,))
                msg = "Recarga rechazada"
            elif ac == "pagar_ret":
                db.execute("UPDATE movimientos SET estado='Pagado' WHERE id=?", (mid,))
                msg = "Retiro PAGADO"
            elif ac == "rechazar_ret":
                mov = db.execute("SELECT usuario_id, monto FROM movimientos WHERE id=? AND estado='Pendiente'", (mid,)).fetchone()
                if mov:
                    db.execute("UPDATE movimientos SET estado='Rechazado' WHERE id=?", (mid,))
                    db.execute("UPDATE usuarios SET saldo=saldo+? WHERE id=?", (abs(mov["monto"]), mov["usuario_id"]))
                    msg = 
                    "Retiro rechazado"                msg = "Retiro rechazado"
            elif ac == "cuenta":
                db.execute("UPDATE config_pago SET alias=?, cbu=?, titular=? WHERE id=1", (request.form.get("alias",""), request.form.get("cbu",""), request.form.get("titular","")))
                msg = "Cuenta guardada"
            elif ac == "sumar":
                db.execute("UPDATE usuarios SET saldo=saldo+? WHERE id=?", (monto, uid))
                msg = "Saldo acreditado"
        usuarios = db.execute("SELECT * FROM usuarios ORDER BY id DESC").fetchall()
        movs = db.execute("SELECT m.*, u.celular, u.nombre FROM movimientos m LEFT JOIN usuarios u ON m.usuario_id=u.id ORDER BY m.id DESC LIMIT 80").fetchall()
        cfg = db.execute("SELECT * FROM config_pago WHERE id=1").fetchone()
        h = f"<html><head><meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:sans-serif;background:#111;color:#fff;padding:12px}} .c{{background:#222;padding:12px;border-radius:10px;margin-bottom:12px}} input,button{{padding:8px;margin:3px;border-radius:6px;border:none}} button{{background:#7c3aed;color:#fff;font-weight:bold}} .ok{{background:#16a34a}} .no{{background:#dc2626}}</style></head><body><h2>Panel Nuevo LUXORA</h2><p style='color:#4ade80'>{msg}</p>"
        h += f"<div class='c'><h3>Cuenta Cobro</h3><form method='post'><input type='hidden' name='ac' value='cuenta'><input name='alias' value='{cfg['alias'] if cfg else ''}' placeholder='Alias'><input name='cbu' value='{cfg['cbu'] if cfg else ''}' placeholder='CBU'><input name='titular' value='{cfg['titular'] if cfg else ''}' placeholder='Titular'><button>Guardar</button></form></div>"
        h += "<div class='c'><h3>Retiros Pendientes</h3>"
        for m in movs:
            if "retiro" in str(m["tipo"]).lower() and str(m["estado"]).lower() == "pendiente":
                h += f"<div>ID:{m['usuario_id']} | {m['celular']} | <b>${m['monto']}</b> | {m['detalle']}<form method='post' style='display:inline'><input type='hidden' name='ac' value='pagar_ret'><input type='hidden' name='mid' value='{m['id']}'><button class='ok'>Pagar</button></form><form method='post' style='display:inline'><input type='hidden' name='ac' value='rechazar_ret'><input type='hidden' name='mid' value='{m['id']}'><input type='hidden' name='uid' value='{m['usuario_id']}'><input type='hidden' name='monto' value='{m['monto']}'><button class='no'>Rechazar</button></form></div><hr>"
        h += "</div><div class='c'><h3>Recargas Pendientes</h3>"
        for m in movs:
            if "recarga" in str(m["tipo"]).lower() and str(m["estado"]).lower() == "pendiente":
                h += f"<div>ID:{m['usuario_id']} | {m['celular']} | <b>${m['monto']}</b> | {m['detalle']}<form method='post' style='display:inline'><input type='hidden' name='ac' value='aprobar_rec'><input type='hidden' name='mid' value='{m['id']}'><input type='hidden' name='uid' value='{m['usuario_id']}'><input type='hidden' name='monto' value='{m['monto']}'><button class='ok'>Aprobar</button></form><form method='post' style='display:inline'><input type='hidden' name='ac' value='rechazar_rec'><input type='hidden' name='mid' value='{m['id']}'><button class='no'>Rechazar</button></form></div><hr>"
        h += f"</div><div class='c'><h3>Usuarios ({len(usuarios)})</h3>"
        for u in usuarios:
            h += f"<div>ID:{u['id']} | {u['celular']} ({u['nombre']}) | Saldo: <b>${u['saldo']}</b><form method='post' style='display:inline'><input type='hidden' name='ac' value='sumar'><input type='hidden' name='uid' value='{u['id']}'><input name='monto' type='number' placeholder='$' style='width:70px'><button>+Saldo</button></form></div><hr>"
        return h + "</div></body></html>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
      
        
        
