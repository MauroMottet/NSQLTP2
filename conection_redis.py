from flask import Flask, redirect, request, render_template_string
import redis

# Se crea la aplicación Flask
app = Flask(__name__)

# Nos conectamos al docker con redis
# decode_responses=True hace que Redis devuelva strings en vez de bytes
r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

# Capitulos de la serie
CAPS = [
    "S01E01-The Mandalorian", "S01E02-The Child", "S01E03-The Sin",
    "S01E04-Sanctuary", "S01E05-The Gunslinger", "S01E06-The Prisoner",
    "S01E07-The Reckoning", "S01E08-Redemption",
    "S02E01-The Marshal", "S02E02-The Passenger", "S02E03-The Heiress",
    "S02E04-The Siege", "S02E05-The Jedi", "S02E06-The Tragedy",
    "S02E07-The Believer", "S02E08-The Rescue",
    "S03E01-The Apostate", "S03E02-The Mines of Mandalore", "S03E03-The Convert",
    "S03E04-The Foundling", "S03E05-The Pirate", "S03E06-Guns for Hire",
    "S03E07-The Spies", "S03E08-The Return",
]

# codigo HTML generado por claude
HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>The Mandalorian - Alquiler</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: #1a1a2e; color: #eee; padding: 20px; }
        h1 { text-align: center; margin-bottom: 20px; color: #f5c518; }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; max-width: 960px; margin: 0 auto; }
        .card { background: #16213e; border-radius: 8px; padding: 12px; border-left: 4px solid #0f3460; }
        .card h3 { font-size: .85em; margin-bottom: 6px; }
        .badge { padding: 2px 8px; border-radius: 10px; font-size: .7em; font-weight: bold; text-transform: uppercase; display: inline-block; }
        .disponible { background: #2ecc71; color: #000; }
        .reservado { background: #f39c12; color: #000; }
        .alquilado { background: #e74c3c; color: #fff; }
        button { padding: 5px 12px; border: none; border-radius: 5px; cursor: pointer; font-size: .75em; font-weight: bold; }
        .btn-a { background: #3498db; color: #fff; }
        .btn-p { background: #2ecc71; color: #000; }
        input { width: 60px; padding: 4px; border-radius: 4px; border: 1px solid #555; background: #0f3460; color: #fff; }
        .msg { text-align: center; padding: 8px; margin: 0 auto 12px; max-width: 960px; border-radius: 6px; }
        .msg-ok { background: #2ecc7133; border: 1px solid #2ecc71; }
        .msg-err { background: #e74c3c33; border: 1px solid #e74c3c; }
    </style>
</head>
<body>
<h1>⭐ The Mandalorian - Alquiler</h1>
{% if mensaje %}<div class="msg msg-ok">{{ mensaje }}</div>{% endif %}
{% if error %}<div class="msg msg-err">{{ error }}</div>{% endif %}
<div class="grid">
{% for cod, nombre, estado in capitulos %}
    <div class="card">
        <h3>{{ nombre }}</h3>
        <span class="badge {{ estado }}">{{ estado }}</span><br><br>
        {% if estado == 'disponible' %}
            <form action="/alquilar/{{ cod }}" method="post" style="display:inline">
                <button class="btn-a">Alquilar</button>
            </form>
        {% elif estado == 'reservado' %}
            <form action="/confirmar_pago" method="post" style="display:inline">
                <input type="hidden" name="codigo" value="{{ cod }}">
                <input type="number" name="precio" placeholder="$" min="1" required>
                <button class="btn-p">Pagar</button>
            </form>
        {% endif %}
    </div>
{% endfor %}
</div>
</body>
</html>
"""


# Consulta Redis para saber si un capitulo esta disponible, reservado o alquilado
def estado(cod):
    if r.exists(f"alquiler:{cod}"): return "alquilado"
    if r.exists(f"reserva:{cod}"): return "reservado"
    return "disponible"


# Pagina principal: muestra todos los capitulos con su estado
@app.route('/')
def index():
    capitulos = [(c.split("-")[0], c, estado(c.split("-")[0])) for c in CAPS]
    return render_template_string(HTML, capitulos=capitulos, mensaje=request.args.get("msg"), error=request.args.get("err"))


# Alquilar: reserva un capitulo por 4 minutos (si no se paga, se libera solo)
@app.route('/alquilar/<cod>', methods=['POST'])
def alquilar(cod):
    if estado(cod) != "disponible":
        return redirect("/?err=No disponible")
    r.set(f"reserva:{cod}", 1, ex=240)
    return redirect(f"/?msg={cod} reservado 4 min. Confirme pago.")


# Confirmar pago: registra el alquiler por 24 horas
@app.route('/confirmar_pago', methods=['POST'])
def pagar():
    cod = request.form["codigo"]
    precio = request.form["precio"]
    if not r.exists(f"reserva:{cod}"):
        return redirect(f"/?err=Sin reserva activa para {cod}")
    r.delete(f"reserva:{cod}")
    r.set(f"alquiler:{cod}", precio, ex=86400)
    return redirect(f"/?msg={cod} alquilado 24hs. Precio: ${precio}")


# Inicia el servidor en el puerto 5000
if __name__ == '__main__':
    app.run(debug=True, port=5000)