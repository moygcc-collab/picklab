# ============================================
# EDICION DE PICKLAB
# Edicion: jueves 3 de diciembre de 2026 (NFL semana 13, props NBA y NHL de hoy, LaLiga y Bundesliga)
#
# Aqui van los datos que se juntan a mano (estadisticas, contexto y, si la API
# no los trae, momios). La decision de cada pick la toma motor.py.
# Si existe datos/lineas.json (The Odds API), esas ligas usan los momios de la API
# con el mejor precio entre todas las casas, y las tablas de aqui alimentan el modelo.
#
# Uso: python edicion.py  -> escribe web/picks.js y actualiza el historial
# ============================================

import json
from datetime import datetime, timezone
from calcular_picks import prob_implicita, a_decimal, a_americano
import motor
import api_picks
import historial

EDICION = "jueves 3 de diciembre"
FECHA_EDICION = "2026-12-03"  # para el historial (AAAA-MM-DD)

sin_comision = motor.sin_comision


def texto_linea(punto):
    if punto == int(punto):
        return str(int(punto))
    return str(punto)

# ---------- NBA: props de esta noche ----------

# Jueves 3 dic: Jazz @ Trail Blazers, lineas y momios de los dos lados de BetMGM (blog de props del 3 dic).
# Valores: ultimos 10 de StatMuse (del mas viejo al mas nuevo). OJO: la pagina de StatMuse llega al 27 nov (POR) y 29 nov (UTA),
# no incluye el partido del 1 dic. Mitchell y Giddey no entran: StatMuse no traia sus partidos recientes.
SAO = "ScoresAndOdds"
MGM = "BetMGM"
P_UTA_POR = ("uta_por", "Jazz @ Trail Blazers", "2026-12-04T03:00:00Z")
AVDIJA_PTS = [22, 15, 24, 28, 34, 27, 20, 31, 33, 26]
AVDIJA_REB = [9, 4, 6, 3, 6, 8, 9, 3, 12, 7]
AVDIJA_AST = [11, 1, 8, 6, 4, 4, 5, 7, 7, 7]
AVDIJA_MIN = [39, 24, 34, 35, 35, 30, 36, 30, 36, 37]
CLINGAN_REB = [13, 12, 11, 10, 12, 13, 13, 18, 8, 12]
CLINGAN_MIN = [26, 30, 27, 22, 32, 26, 31, 29, 21, 31]
GEORGE_PTS = [13, 27, 13, 30, 30, 14, 15, 14, 25, 32]
GEORGE_REB = [7, 4, 4, 2, 1, 2, 5, 4, 4, 3]
GEORGE_MIN = [33, 38, 34, 35, 39, 36, 26, 33, 38, 39]
PROPS_NBA = [
    ["Deni Avdija", "Trail Blazers", P_UTA_POR, "Puntos", 23.5, -120, -110, MGM, MGM, AVDIJA_PTS],
    ["Deni Avdija", "Trail Blazers", P_UTA_POR, "Rebotes", 7.5, -110, -120, MGM, MGM, AVDIJA_REB],
    ["Deni Avdija", "Trail Blazers", P_UTA_POR, "Asistencias", 5.5, -115, -115, MGM, MGM, AVDIJA_AST],
    ["Donovan Clingan", "Trail Blazers", P_UTA_POR, "Rebotes", 12.5, 100, -135, MGM, MGM, CLINGAN_REB],
    ["Keyonte George", "Jazz", P_UTA_POR, "Puntos", 20.5, -120, -110, MGM, MGM, GEORGE_PTS],
    ["Keyonte George", "Jazz", P_UTA_POR, "Rebotes", 3.5, -115, -115, MGM, MGM, GEORGE_REB],
]


# ---------- NFL semana 11: props de jugadores ----------
# Mismo formato. Valores: todos los partidos que jugo en 2026 (NFL.com game logs), del mas viejo al mas nuevo.
# Semana 13: sin props NFL con momio de los dos lados y game logs verificados en esta edicion
PROPS_NFL = [
]

# ---------- Minutos y proyeccion (props) ----------
# MINUTOS: minutos de cada uno de sus ultimos partidos, en el mismo orden que sus valores.
#   {"Jalen Brunson": [34, 36, 33, ...]}   (Land of Basketball / StatMuse traen los minutos)
#   Con minutos, el motor usa "produccion por minuto x minutos de hoy" (pesa 70%) y la racha (30%).
# PROYECCION: ajustes verificados para hoy:
#   "min": minutos esperados (ej. 38 si sale un titular de su posicion), "factor": ajuste por rival/uso (1.05 = +5%),
#   "texto": por que.   {"Jalen Brunson": {"min": 37, "factor": 1.05, "texto": "Sin Anunoby: mas tiros"}}
MINUTOS = {
    "Deni Avdija": AVDIJA_MIN, "Donovan Clingan": CLINGAN_MIN, "Keyonte George": GEORGE_MIN,
}
PROYECCION = {
}


# ---------- Draftea (o cualquier casa con lineas alternas) ----------
# Si en Draftea ves otra linea para un jugador de arriba, pegala aqui con su momio:
#   [jugador, mercado, lado, linea, momio]   ej. ["Jalen Brunson", "Puntos", "Over", 22.5, -250]
# El motor la evalua con la linea principal del mercado + sus ultimos partidos y,
# si pasa las reglas (55%, 3% de ventaja, nivel A o B), sale como pick.
DRAFTEA = [
]


# ---------- NFL: lineas de la semana 13 ----------
# Equipo: (partidos jugados, puntos a favor, puntos en contra)
# ESPN UK, tabla 2026 consultada el 3 dic (partidos = ganados + perdidos + empates).
NFL_EQUIPOS = {
    "BUF": ("Bills", 11, 326, 218), "MIA": ("Dolphins", 11, 169, 273), "NE": ("Patriots", 11, 256, 252),
    "NYJ": ("Jets", 12, 244, 290), "CLE": ("Browns", 11, 201, 236), "PIT": ("Steelers", 11, 241, 206),
    "BAL": ("Ravens", 12, 265, 320), "CIN": ("Bengals", 11, 317, 224), "TEN": ("Titans", 11, 217, 327),
    "IND": ("Colts", 12, 241, 331), "HOU": ("Texans", 11, 285, 245), "JAX": ("Jaguars", 11, 324, 187),
    "LAC": ("Chargers", 11, 178, 301), "DEN": ("Broncos", 11, 241, 237), "KC": ("Chiefs", 11, 281, 176),
    "LV": ("Raiders", 12, 291, 340), "PHI": ("Eagles", 11, 206, 275), "WSH": ("Commanders", 11, 245, 260),
    "NYG": ("Giants", 11, 260, 244), "DAL": ("Cowboys", 12, 375, 351), "MIN": ("Vikings", 11, 214, 175),
    "GB": ("Packers", 11, 239, 247), "CHI": ("Bears", 11, 301, 232), "DET": ("Lions", 11, 323, 259),
    "ATL": ("Falcons", 11, 215, 286), "NO": ("Saints", 11, 224, 276), "TB": ("Buccaneers", 11, 243, 247),
    "CAR": ("Panthers", 11, 292, 289), "ARI": ("Cardinals", 12, 208, 350), "SEA": ("Seahawks", 11, 240, 195),
    "LAR": ("Rams", 11, 274, 200), "SF": ("49ers", 11, 336, 223),
}

# visitante, local, spread del local, momio visitante, momio local, total, over, under, hora UTC, neutral
# Semana 13 (jueves 3 a lunes 7 dic): consenso de VegasInsider (actualizado 2 dic, 9:53 pm ET).
CASA_NFL = "Consenso VegasInsider"
NFL_PARTIDOS = [
    ("KC", "LAR", 1.5, -108, -111, 42.5, -118, -102, "2026-12-04T01:15:00Z", False),
    ("LAC", "TB", -6.5, -105, -114, 40.5, -110, -109, "2026-12-06T18:00:00Z", False),
    ("SF", "NYG", 6.5, -107, -112, 46.5, -104, -115, "2026-12-06T18:00:00Z", False),
    ("JAX", "CHI", -3, -114, -106, 45.5, -114, -105, "2026-12-06T18:00:00Z", False),
    ("GB", "NO", 5.5, -114, -105, 43.5, -109, -110, "2026-12-06T18:00:00Z", False),
    ("DET", "ATL", 4.5, -114, -105, 54.5, -114, -105, "2026-12-06T18:00:00Z", False),
    ("CIN", "CLE", 7, -106, -113, 42.5, -110, -110, "2026-12-06T18:00:00Z", False),
    ("WSH", "TEN", 3.5, -115, -104, 44.5, -110, -109, "2026-12-06T18:00:00Z", False),
    ("MIA", "DEN", -16.5, -110, -110, 36.5, -102, -118, "2026-12-06T21:05:00Z", False),
    ("PHI", "ARI", 4.5, -110, -110, 38.5, -104, -115, "2026-12-06T21:05:00Z", False),
    ("BUF", "NE", 9.5, -110, -110, 42.5, -119, -101, "2026-12-06T21:25:00Z", False),
    ("CAR", "MIN", -7, -109, -110, 44.5, -103, -116, "2026-12-06T21:25:00Z", False),
    ("HOU", "PIT", 2.5, -114, -105, 38.5, -106, -113, "2026-12-07T01:20:00Z", False),
    ("DAL", "SEA", -6.5, -105, -115, 51.5, -114, -105, "2026-12-08T01:15:00Z", False),
]


# ---------- NHL de hoy: totales ----------
# (partidos, goles a favor, goles en contra)  ESPN standings (3 dic)
NHL_EQUIPOS = {
    "BOS": ("Bruins", 27, 93, 77), "BUF": ("Sabres", 27, 83, 93), "DET": ("Red Wings", 27, 70, 78),
    "FLA": ("Panthers", 28, 91, 81), "MTL": ("Canadiens", 28, 80, 86), "OTT": ("Senators", 29, 95, 83),
    "TB": ("Lightning", 26, 89, 78), "TOR": ("Maple Leafs", 29, 90, 98), "CAR": ("Hurricanes", 27, 111, 58),
    "CBJ": ("Blue Jackets", 25, 63, 79), "NJ": ("Devils", 28, 106, 83), "NYI": ("Islanders", 27, 82, 79),
    "NYR": ("Rangers", 27, 72, 75), "PHI": ("Flyers", 30, 78, 102), "PIT": ("Penguins", 27, 82, 97),
    "WSH": ("Capitals", 25, 88, 90), "CHI": ("Blackhawks", 28, 75, 102), "COL": ("Avalanche", 27, 112, 77),
    "DAL": ("Stars", 27, 80, 70), "MIN": ("Wild", 30, 108, 73), "NSH": ("Predators", 27, 84, 81),
    "STL": ("Blues", 27, 90, 87), "UTA": ("Mammoth", 29, 97, 100), "WPG": ("Jets", 29, 89, 92),
    "ANA": ("Ducks", 29, 107, 110), "CGY": ("Flames", 29, 73, 96), "EDM": ("Oilers", 30, 112, 90),
    "LA": ("Kings", 25, 74, 81), "SJ": ("Sharks", 30, 80, 113), "SEA": ("Kraken", 25, 79, 85),
    "VAN": ("Canucks", 30, 80, 131), "VGK": ("Golden Knights", 29, 100, 88),
}

# visitante, local, linea, over, under, hora UTC
# Jueves 3 dic: totales de FanDuel (paginas de FanDuel Research y OPTIMAL). Blackhawks @ Predators y Sharks @ Rangers
# tienen linea entera (6) y el modelo no maneja el empate exacto, asi que no entran.
CASA_NHL = "FanDuel"
NHL_PARTIDOS = [
    ("NJ", "OTT", 5.5, -134, 110, "2026-12-04T00:00:00Z"),
    ("PHI", "NYI", 5.5, -132, 108, "2026-12-04T00:30:00Z"),
]


# ---------- Futbol: totales ----------
# Jueves 3 dic: Premier no entra (no encontramos total con momio de los dos lados de una casa nombrada).
# LaLiga y Bundesliga: Over/Under 2.5 con el mejor precio de cada lado entre casas del Reino Unido
# (Coral, William Hill, Grosvenor, BetMGM) segun The Football Faithful; los dos lados vienen de casas distintas.
# Tablas: Sports Mole (3 dic). Formato: (partidos, goles a favor, goles en contra); partidos: (local, visitante, linea, over, under, hora UTC).
EPL_EQUIPOS = {}
EPL_PARTIDOS = []
LALIGA_EQUIPOS = {
    "Barcelona": (15, 58, 17), "Real Madrid": (15, 38, 13), "Atletico Madrid": (15, 30, 14), "Real Betis": (14, 21, 17),
    "Sevilla": (14, 22, 22), "Real Sociedad": (15, 25, 31), "Racing de Santander": (14, 23, 33), "Athletic Bilbao": (13, 19, 15),
    "Alaves": (14, 20, 19), "Villarreal": (14, 21, 19), "Espanyol": (14, 14, 14), "Osasuna": (14, 14, 24),
    "Deportivo La Coruna": (14, 17, 22), "Rayo Vallecano": (13, 16, 22), "Celta Vigo": (14, 12, 14), "Valencia": (14, 10, 21),
    "Getafe": (14, 8, 21), "Levante": (14, 18, 25), "Elche": (14, 17, 24), "Malaga": (14, 12, 28),
}
LALIGA_PARTIDOS = [
    ("Alaves", "Espanyol", 2.5, 105, -125, "2026-12-04T20:00:00Z"),
    ("Racing de Santander", "Deportivo La Coruna", 2.5, -189, 162, "2026-12-05T13:00:00Z"),
    ("Rayo Vallecano", "Levante", 2.5, -143, 120, "2026-12-05T15:15:00Z"),
]
BUNDES_EQUIPOS = {
    "Borussia Dortmund": (11, 18, 9), "Bayern Munich": (11, 30, 10), "Freiburg": (11, 23, 12), "RB Leipzig": (11, 34, 16),
    "Bayer Leverkusen": (11, 26, 18), "Werder Bremen": (11, 24, 18), "Eintracht Frankfurt": (11, 18, 22), "Augsburg": (11, 27, 21),
    "Stuttgart": (11, 17, 17), "FC Koln": (11, 16, 15), "SC Paderborn": (11, 16, 16), "Mainz 05": (11, 21, 23),
    "Elversberg": (11, 17, 24), "Hamburger SV": (11, 10, 24), "Hoffenheim": (11, 16, 22), "Schalke 04": (11, 6, 19),
    "Union Berlin": (11, 9, 28), "Borussia Monchengladbach": (11, 15, 29),
}
BUNDES_PARTIDOS = [
    ("Bayer Leverkusen", "Borussia Monchengladbach", 2.5, -333, 275, "2026-12-05T14:30:00Z"),
    ("RB Leipzig", "Mainz 05", 2.5, -323, 250, "2026-12-05T14:30:00Z"),
    ("Augsburg", "FC Koln", 2.5, -233, 200, "2026-12-05T14:30:00Z"),
    ("Freiburg", "Hoffenheim", 2.5, -200, 162, "2026-12-05T14:30:00Z"),
    ("Union Berlin", "Hamburger SV", 2.5, -130, 105, "2026-12-05T14:30:00Z"),
]


# ---------- Ultimo enfrentamiento ----------
# Por partido (la misma clave "evento" que usan los picks).
# marcador: [[visitante, puntos], [local, puntos]]  -  los nombres deben ser
# iguales a los que salen en el pick (ej. "Colts +12.5" -> "Colts").
# Solo datos verificados; si no se encuentra, no se pone.
BR = "https://www.basketball-reference.com/boxscores/"
CBS = "https://www.cbssports.com/nfl/gametracker/boxscore/"
ULTIMO_DUELO = {
}

# Ultimo partido de cada jugador contra el rival de hoy (puede ser con otro equipo)
# pts, reb, ast, tri (triples metidos), min (minutos)
ULTIMO_DUELO_JUGADOR = {
}

# Como se suma cada mercado de props con la linea del jugador
MERCADOS = {
    "Puntos": ["pts"], "Rebotes": ["reb"], "Asistencias": ["ast"], "Triples": ["tri"],
    "Puntos + Asistencias": ["pts", "ast"], "Puntos + Rebotes": ["pts", "reb"],
    "Pts + Reb + Ast": ["pts", "reb", "ast"],
}


def comparar(valor, lado, linea):
    # True si pegaba, False si no, None si fue empate exacto
    if valor == linea:
        return None
    if lado == "Over":
        return valor > linea
    return valor < linea


def agregar_duelo(p):
    # Pega al pick el ultimo enfrentamiento y si con la linea de hoy hubiera pegado
    d = ULTIMO_DUELO.get(p["evento"])
    jug = ULTIMO_DUELO_JUGADOR.get(p.get("jugador", ""))
    if d is None and jug is None:
        return
    duelo = {}
    if d is not None:
        duelo.update(d)
    texto = p["pick"]

    if p["tipo"] == "Props" and jug is not None:
        claves = MERCADOS.get(p["mercado"])
        duelo["jugador"] = jug
        if claves:
            valor = sum(jug[c] for c in claves)
            duelo["valor"] = valor
            duelo["pego"] = comparar(valor, p["lado"], p["linea"])
            duelo["resumen"] = (p["jugador"] + " hizo " + str(valor) + " " + p["mercado"].lower() +
                                " vs " + jug["rival"] + " (linea de hoy " + str(p["linea"]) + ")")
    elif p["tipo"] == "Totales" and d is not None:
        lado, linea = texto.split(" ")[0], float(texto.split(" ")[1])
        total = d["marcador"][0][1] + d["marcador"][1][1]
        duelo["valor"] = total
        duelo["pego"] = comparar(total, lado, linea)
        duelo["resumen"] = "Total de " + str(total) + " contra la linea de hoy de " + texto_linea(linea)
    elif p["tipo"] == "Spreads" and d is not None:
        equipo = texto.rsplit(" ", 1)[0]
        handicap = float(texto.rsplit(" ", 1)[1])
        marcador = dict((e, pts) for e, pts in d["marcador"])
        if equipo in marcador:
            rival = [e for e in marcador if e != equipo][0]
            margen = marcador[equipo] - marcador[rival]
            duelo["valor"] = margen
            duelo["pego"] = comparar(margen + handicap, "Over", 0)
            duelo["resumen"] = (equipo + (" gano por " + str(margen) if margen > 0 else " perdio por " + str(-margen)) +
                                "; con " + texto.rsplit(" ", 1)[1] + " hoy")
    p["duelo"] = duelo


# ---------- Contexto (solo datos verificados) ----------
# Cada ajuste dice a quien ayuda: "Over", "Under" o el nombre del equipo, y cuanto (0.01 = 1 punto).
# El motor los suma con un tope de 5 puntos.
def ajuste(efecto, delta, texto):
    return {"efecto": efecto, "delta": delta, "texto": texto}

# Por jugador (props)
CONTEXTO_JUGADOR = {
}

# Por partido (clave "evento" o, para la API, el texto "Visitante @ Local")
CONTEXTO_EVENTO = {
}

# Estadisticas por liga para el modelo de los picks de la API (pj, a favor, en contra).
# Los nombres pueden ser cortos ("Chiefs"): se buscan dentro del nombre completo de la API.
ALIAS = {"Man City": "Manchester City", "Man United": "Manchester United", "Nottm Forest": "Nottingham Forest",
         "Hull City": "Hull", "Ipswich": "Ipswich Town"}


def tablas_api():
    tablas = {
        "americanfootball_nfl": dict((v[0], v[1:]) for v in NFL_EQUIPOS.values()),
        "icehockey_nhl": dict((v[0], v[1:]) for v in NHL_EQUIPOS.values()),
    }
    for liga, (equipos, partidos, prefijo, clave_api, casa) in FUTBOL_LIGAS.items():
        tablas[clave_api] = equipos
    return tablas

# Ultimos 10 de jugadores para props de la API: {"Jugador": {"player_points": [...]}}
ULTIMOS_API = {}

# ---------- Armar candidatos con los datos de arriba ----------

CLAVE_MERCADO = {"Puntos": "pts", "Rebotes": "reb", "Asistencias": "ast", "Triples": "tri"}


def picks_props(lista, grupo, liga):
    salida = []
    for fila in lista:
        jugador, equipo, partido, mercado, linea, over, under, casa, fuente, valores = fila[:10]
        otras = fila[10] if len(fila) > 10 else []
        opciones = []
        if over is not None and under is not None:
            p_over, p_under = sin_comision(over, under)
            libros = [(casa, over, under)] + list(otras)
            if len(libros) > 1:
                # Consenso: promedio de las probabilidades sin comision y el mejor precio de cada lado
                p_over = sum(sin_comision(o, u)[0] for _, o, u in libros) / len(libros)
                p_under = 1 - p_over
                mejor_o = max(libros, key=lambda x: a_decimal(x[1]))
                mejor_u = max(libros, key=lambda x: a_decimal(x[2]))
                opciones = [("Over", mejor_o[1], p_over, True, mejor_o[0]), ("Under", mejor_u[2], p_under, True, mejor_u[0])]
            else:
                opciones = [("Over", over, p_over, True, casa), ("Under", under, p_under, True, casa)]
        elif over is not None:
            opciones = [("Over", over, prob_implicita(over), False, casa)]
        else:
            opciones = [("Under", under, prob_implicita(under), False, casa)]
        mejor = None
        for lado, momio, p_m, dos, casa_lado in opciones:
            c = {
                "evento": partido[0], "grupo": grupo, "liga": liga, "partido": partido[1], "fecha": partido[2],
                "tipo": "Props", "mercado": mercado, "jugador": jugador, "equipo": equipo,
                "pick": jugador + " " + lado + " " + str(linea), "lado": lado, "linea": linea,
                "momio": momio, "casa": casa_lado, "casas": 1 + len(otras) if dos else 1, "p_mercado": p_m, "dos_lados": dos,
                "valores": valores, "ajustes": CONTEXTO_JUGADOR.get(jugador, []),
                "minutos": MINUTOS.get(jugador) if len(MINUTOS.get(jugador) or []) == len(valores) else None,
                "min_proy": (PROYECCION.get(jugador) or {}).get("min"),
                "factor_proy": (PROYECCION.get(jugador) or {}).get("factor", 1.0),
                "proy_texto": (PROYECCION.get(jugador) or {}).get("texto"),
                "base": "Ultimos " + str(len(valores)) + " partidos + momio. Linea via " + fuente +
                        (", partidos via StatMuse / Land of Basketball" if grupo == "NBA" else ", partidos via NFL.com"),
            }
            agregar_duelo(c)
            motor.evaluar(c)
            if mejor is None or c["ventaja"] > mejor["ventaja"]:
                mejor = c
        ordenados = sorted(valores)
        mejor.update({"promedio": round(sum(valores) / len(valores), 1), "mediana": ordenados[len(ordenados) // 2],
                      "maximo": max(valores), "minimo": min(valores)})
        salida.append(mejor)
    return salida


def picks_draftea(props):
    # Lineas alternas reales (con momio) que el usuario pega en DRAFTEA
    salida = []
    for jugador, mercado, lado, linea, momio in DRAFTEA:
        base = None
        for c in props:
            if c["jugador"] == jugador and c["mercado"] == mercado:
                base = c
        if base is None:
            print("OJO: Draftea sin linea principal para", jugador, mercado)
            continue
        b = dict(base)
        if b["lado"] != lado and not b.get("dos_lados"):
            print("OJO: Draftea pide el otro lado y solo tenemos un lado del momio:", jugador, mercado)
            continue
        if b["lado"] != lado:
            # Voltear al lado pedido usando la probabilidad del otro lado
            b["lado"] = lado
            b["p_mercado"] = 1 - b["p_mercado"]
        alt = motor.alterna(b, linea, momio, "Draftea")
        alt["base"] = "Linea alterna de Draftea: mercado de la linea principal + ultimos partidos"
        salida.append(alt)
    return salida


def pick_equipo(evento, grupo, liga, partido, fecha, tipo, mercado, texto, momio, p_m, p_e, muestra, explicacion, extra, casa):
    c = {
        "evento": evento, "grupo": grupo, "liga": liga, "partido": partido, "fecha": fecha,
        "tipo": tipo, "mercado": mercado, "pick": texto, "momio": momio, "casa": casa, "casas": 1,
        "p_mercado": p_m, "dos_lados": True, "p_modelo": p_e, "muestra": muestra,
        "peso_modelo": motor.PESO_MAX_EQUIPOS * min(1, muestra / 8),
        "modelo_texto": explicacion, "explicacion": explicacion,
        "ajustes": CONTEXTO_EVENTO.get(evento, []),
        "base": "Modelo con estadisticas de la temporada + momio sin comision + contexto",
    }
    c.update(extra)
    agregar_duelo(c)
    return motor.evaluar(c)


def mejor_de(a, b):
    return a if a["ventaja"] >= b["ventaja"] else b


def picks_nfl():
    salida = []
    for vis, loc, spread_loc, m_vis, m_loc, total, m_over, m_under, fecha, neutral in NFL_PARTIDOS:
        nv, gv, pfv, pav = NFL_EQUIPOS[vis]
        nl, gl, pfl, pal = NFL_EQUIPOS[loc]
        casa_v = 0 if neutral else 1.0
        pts_loc = (pfl / gl + pav / gv) / 2 + casa_v
        pts_vis = (pfv / gv + pal / gl) / 2 - casa_v
        proy_total = pts_loc + pts_vis
        margen = pts_loc - pts_vis
        partido = nv + " @ " + nl + (" (Estadio Banorte, CDMX)" if neutral else "")
        evento = "nfl_" + vis + "_" + loc
        muestra = min(gv, gl)

        p_over_m, p_under_m = sin_comision(m_over, m_under)
        p_over = motor.normal_mayor(total, proy_total, 13.5)
        expl = ("Con sus puntos a favor y en contra de la temporada proyectamos " + nl + " " + str(round(pts_loc, 1)) +
                " y " + nv + " " + str(round(pts_vis, 1)) + ": " + str(round(proy_total, 1)) + " puntos")
        a = pick_equipo(evento, "NFL", "NFL", partido, fecha, "Totales", "Total de puntos", "Over " + texto_linea(total),
                        m_over, p_over_m, p_over, muestra, expl, {"lado": "Over"}, CASA_NFL)
        b = pick_equipo(evento, "NFL", "NFL", partido, fecha, "Totales", "Total de puntos", "Under " + texto_linea(total),
                        m_under, p_under_m, 1 - p_over, muestra, expl, {"lado": "Under"}, CASA_NFL)
        salida.append(mejor_de(a, b))

        p_vis_m, p_loc_m = sin_comision(m_vis, m_loc)
        p_loc = motor.normal_mayor(-spread_loc, margen, 13.5)
        s_loc = ("+" if spread_loc > 0 else "") + texto_linea(spread_loc)
        s_vis = ("+" if -spread_loc > 0 else "") + texto_linea(-spread_loc)
        expl = "Proyectamos que " + nl + " termine con margen de " + ("+" if margen > 0 else "") + str(round(margen, 1)) + " puntos"
        a = pick_equipo(evento, "NFL", "NFL", partido, fecha, "Spreads", "Spread", nl + " " + s_loc, m_loc, p_loc_m, p_loc,
                        muestra, expl, {"equipo_pick": nl, "rival_pick": nv}, CASA_NFL)
        b = pick_equipo(evento, "NFL", "NFL", partido, fecha, "Spreads", "Spread", nv + " " + s_vis, m_vis, p_vis_m, 1 - p_loc,
                        muestra, expl, {"equipo_pick": nv, "rival_pick": nl}, CASA_NFL)
        salida.append(mejor_de(a, b))
    return salida


def picks_nhl():
    salida = []
    for vis, loc, total, m_over, m_under, fecha in NHL_PARTIDOS:
        nv, gv, gfv, gav = NHL_EQUIPOS[vis]
        nl, gl, gfl, gal = NHL_EQUIPOS[loc]
        lam_loc = (gfl / gl + gav / gv) / 2
        lam_vis = (gfv / gv + gal / gl) / 2
        lam = lam_loc + lam_vis
        p_over = motor.poisson_mayor(total, lam)
        p_over_m, p_under_m = sin_comision(m_over, m_under)
        expl = ("Con sus goles a favor y en contra esperamos " + str(round(lam, 2)) + " goles (" + nl + " " +
                str(round(lam_loc, 2)) + ", " + nv + " " + str(round(lam_vis, 2)) + ")")
        evento = "nhl_" + vis + "_" + loc
        args = (evento, "NHL", "NHL", nv + " @ " + nl, fecha, "Totales", "Total de goles")
        a = pick_equipo(*args, "Over " + texto_linea(total), m_over, p_over_m, p_over, min(gv, gl), expl, {"lado": "Over"}, CASA_NHL)
        b = pick_equipo(*args, "Under " + texto_linea(total), m_under, p_under_m, 1 - p_over, min(gv, gl), expl, {"lado": "Under"}, CASA_NHL)
        salida.append(mejor_de(a, b))
    return salida


# Ligas de futbol con datos manuales: nombre -> (tabla de equipos, partidos, prefijo, clave de la API, casa)
# Para agregar otra liga (LaLiga, Serie A, Liga MX...) copia el formato de EPL_EQUIPOS y EPL_PARTIDOS.
FUTBOL_LIGAS = {
    "Premier League": (EPL_EQUIPOS, EPL_PARTIDOS, "epl", "soccer_epl", "DraftKings"),
    "LaLiga": (LALIGA_EQUIPOS, LALIGA_PARTIDOS, "laliga", "soccer_spain_la_liga", "Mejor precio UK"),
    "Bundesliga": (BUNDES_EQUIPOS, BUNDES_PARTIDOS, "bundes", "soccer_germany_bundesliga", "Mejor precio UK"),
}


def picks_futbol(liga, equipos, partidos, prefijo, casa):
    prom = sum(e[1] for e in equipos.values()) / sum(e[0] for e in equipos.values())
    salida = []
    for loc, vis, total, m_over, m_under, fecha in partidos:
        gl, fl, al = equipos[loc]
        gv, fv, av = equipos[vis]
        # Fuerza de ataque y defensa, jalada 50% hacia el promedio de la liga
        ataque_loc = 0.5 + 0.5 * (fl / gl) / prom
        defensa_loc = 0.5 + 0.5 * (al / gl) / prom
        ataque_vis = 0.5 + 0.5 * (fv / gv) / prom
        defensa_vis = 0.5 + 0.5 * (av / gv) / prom
        lam_loc = prom * 1.1 * ataque_loc * defensa_vis
        lam_vis = prom * 0.9 * ataque_vis * defensa_loc
        lam = lam_loc + lam_vis
        p_over = motor.poisson_mayor(total, lam)
        p_over_m, p_under_m = sin_comision(m_over, m_under)
        expl = ("Con sus goles a favor y en contra en " + liga + " esperamos " + str(round(lam, 2)) + " goles (" + loc + " " +
                str(round(lam_loc, 2)) + ", " + vis + " " + str(round(lam_vis, 2)) + ")")
        evento = prefijo + "_" + loc + "_" + vis
        args = (evento, "Futbol", liga, loc + " vs " + vis, fecha, "Totales", "Total de goles")
        a = pick_equipo(*args, "Over " + texto_linea(total), m_over, p_over_m, p_over, min(gl, gv), expl, {"lado": "Over"}, casa)
        b = pick_equipo(*args, "Under " + texto_linea(total), m_under, p_under_m, 1 - p_over, min(gl, gv), expl, {"lado": "Under"}, casa)
        salida.append(mejor_de(a, b))
    return salida


# ---------- Juntar todo ----------

ORDEN_GRUPOS = ["NFL", "NBA", "Futbol", "MLB", "NHL", "UFC", "Tenis"]


def main():
    candidatos = []
    analizados = {}
    ligas_por_grupo = {}

    def contar(grupo, liga, n):
        analizados[grupo] = analizados.get(grupo, 0) + n
        ligas_por_grupo.setdefault(grupo, [])
        if liga not in ligas_por_grupo[grupo]:
            ligas_por_grupo[grupo].append(liga)

    # 1. Datos manuales (solo para las ligas que la API no trae)
    props_manual = []
    if not api_picks.hay_props("basketball_nba"):
        props_manual += picks_props(PROPS_NBA, "NBA", "NBA")
        contar("NBA", "NBA", len(set(x[2][0] for x in PROPS_NBA)))
    if not api_picks.hay_props("americanfootball_nfl"):
        props_manual += picks_props(PROPS_NFL, "NFL", "NFL")
    candidatos += props_manual + picks_draftea(props_manual)
    if not api_picks.hay_api("americanfootball_nfl"):
        candidatos += picks_nfl()
        contar("NFL", "NFL", len(NFL_PARTIDOS))
    if not api_picks.hay_api("icehockey_nhl"):
        candidatos += picks_nhl()
        contar("NHL", "NHL", len(NHL_PARTIDOS))
    for liga, (equipos, partidos, prefijo, clave_api, casa) in FUTBOL_LIGAS.items():
        if partidos and not api_picks.hay_api(clave_api):
            candidatos += picks_futbol(liga, equipos, partidos, prefijo, casa)
            contar("Futbol", liga, len(partidos))

    # 2. The Odds API (todas las ligas activas)
    contexto_api = dict(CONTEXTO_EVENTO)
    lineas_api, por_grupo = api_picks.candidatos_lineas(tablas_api(), ALIAS, contexto_api)
    for c in lineas_api:
        agregar_duelo(c)
        motor.evaluar(c)
    props_api = api_picks.candidatos_props(ULTIMOS_API, CONTEXTO_JUGADOR)
    candidatos += lineas_api + props_api
    for g, n in por_grupo.items():
        analizados[g] = analizados.get(g, 0) + n
    for c in lineas_api + props_api:
        ligas_por_grupo.setdefault(c["grupo"], [])
        if c["liga"] not in ligas_por_grupo[c["grupo"]]:
            ligas_por_grupo[c["grupo"]].append(c["liga"])

    # 3. Quitar partidos que ya empezaron y filtrar: solo lo que pasa las reglas del motor
    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    candidatos = [c for c in candidatos if c["fecha"] > ahora]
    picks = [c for c in candidatos if c["publicar"]]
    # Tope por partido: los picks del mismo partido estan conectados (si sale bajo, fallan juntos)
    picks.sort(key=lambda p: (p["score"], p["prob"]), reverse=True)
    por_partido = {}
    filtrados = []
    for p in picks:
        if motor.TOPE_POR_PARTIDO and por_partido.get(p["evento"], 0) >= motor.TOPE_POR_PARTIDO:
            continue
        por_partido[p["evento"]] = por_partido.get(p["evento"], 0) + 1
        filtrados.append(p)
    picks = filtrados

    # Lineas alternas (para Draftea): de cada prop, que tan seguro es bajar (o subir) la linea
    escalera = []
    for c in candidatos:
        if c["tipo"] != "Props" or c.get("casa") == "Draftea" or not c.get("valores"):
            continue
        pasos = motor.escalera(c)
        if pasos:
            escalera.append({"grupo": c["grupo"], "jugador": c["jugador"], "equipo": c.get("equipo", ""),
                             "partido": c["partido"], "fecha": c["fecha"], "mercado": c["mercado"],
                             "linea": c["linea"], "lado": c["lado"], "momio": c["momio"], "casa": c["casa"],
                             "prob_principal": round(c["prob"] * 100, 1), "promedio": round(sum(c["valores"]) / len(c["valores"]), 1),
                             "pasos": pasos})
    escalera.sort(key=lambda e: -e["pasos"][0]["prob"])
    descartados = [c["pick"] + " (" + str(c["score"]) + ")" for c in candidatos if not c["publicar"] and c["tipo"] == "Props"]

    # Orden: primero el nivel de confianza, luego la probabilidad
    picks.sort(key=lambda p: (p["score"], p["prob"]), reverse=True)
    for i, p in enumerate(picks):
        p["id"] = i + 1
        p["prob"] = round(p["prob"] * 100, 1)
        p["ventaja"] = round(p["ventaja"] * 100, 1)
        p["implicita"] = round(prob_implicita(p["momio"]) * 100, 1)
        if "p_estadisticas" in p and not p.get("valores"):
            p["modelo"] = p["p_estadisticas"]
            p["mercado_prob"] = p["p_mercado_pct"]
        for k in ["p_mercado", "p_modelo", "peso_modelo", "ajustes", "publicar", "dos_lados", "muestra", "modelo_texto",
                  "minutos", "min_proy", "factor_proy", "proy_texto"]:
            p.pop(k, None)

    # Parlay: los 3 de mas confianza de partidos diferentes (nivel A primero)
    parlay = []
    usados = []
    for p in picks:
        if p["evento"] not in usados and p["prob"] >= 58:
            parlay.append(p["id"])
            usados.append(p["evento"])
        if len(parlay) == 3:
            break
    decimal = 1
    prob_parlay = 1
    for p in picks:
        if p["id"] in parlay:
            decimal *= a_decimal(p["momio"])
            prob_parlay *= p["prob"] / 100

    grupos = {}
    for g in ORDEN_GRUPOS:
        grupos[g] = {"picks": len([p for p in picks if p["grupo"] == g]), "partidos": analizados.get(g, 0),
                     "ligas": ligas_por_grupo.get(g, [])}

    cal = motor.calibracion()
    salida = {
        "actualizado": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "prueba": False,
        "manual": True,
        "api": bool(api_picks.LINEAS),
        "nota": NOTA,
        "fuentes": FUENTES,
        "reglas": {"prob_minima": round(motor.PROB_MINIMA * 100), "ventaja_minima": round(motor.VENTAJA_MINIMA * 100),
                   "calibracion": cal},
        "partidos_analizados": sum(analizados.values()),
        "candidatos": len(candidatos),
        "descartados": descartados,
        "picks": picks,
        "escalera": escalera,
        "parlay": {"ids": parlay, "momio": a_americano(decimal) if parlay else 0, "prob": round(prob_parlay * 100, 1)},
        "grupos": grupos,
    }

    with open("web/picks.js", "w", encoding="utf-8") as archivo:
        archivo.write("window.PICKS = ")
        archivo.write(json.dumps(salida, ensure_ascii=False, indent=1))
        archivo.write(";\n")

    # Historial: calificar lo que se pueda solo, guardar los picks nuevos y actualizar la pagina
    lista = historial.guardar_edicion(picks, FECHA_EDICION)
    historial.escribir_web(historial.aplicar_resultados(historial.calificar_auto(lista)))

    print("Candidatos:", len(candidatos), "| publicados:", len(picks))
    for p in picks:
        print(p["id"], p["nivel"], p["score"], p["grupo"], "|", p["pick"], "|", p["partido"], "|", p["momio"],
              "| prob", p["prob"], "| ventaja", p["ventaja"], "|", p["unidades"], "u | senales", p["senales"])
    print("Parlay:", salida["parlay"])
    print("Escalera (lineas alternas):", len(escalera), "jugadores")
    for e in escalera[:40]:
        print("  ", e["jugador"], e["mercado"], e["lado"], e["linea"], "->",
              ", ".join(str(p["linea"]) + " " + str(p["prob"]) + "% (" + str(p["aciertos"]) + "/" + str(p["partidos"]) + ", min " + str(p["momio_minimo"]) + ")" for p in e["pasos"]))


NOTA = ("Edicion del " + EDICION + ": lineas NFL de la semana 13 (14 partidos, del jueves 3 al lunes 7 dic, consenso de "
        "VegasInsider del 2 dic), 6 props NBA de hoy (Jazz @ Trail Blazers, BetMGM), 2 totales NHL de hoy (FanDuel) y futbol: "
        "3 partidos de LaLiga y 5 de Bundesliga (Over/Under 2.5, mejor precio de cada lado entre casas del Reino Unido). "
        "Premier no entra: no encontramos el total con momio de los dos lados. Los ultimos 10 de StatMuse llegan al 27-29 nov. "
        "Las lineas pueden moverse: revisa tu casa antes de apostar. "
        "Solo se publica con 55% o mas, 3% o mas de ventaja y nivel A o B.")

FUENTES = [
    ["VegasInsider - momios NFL semana 13", "https://www.vegasinsider.com/nfl/nfl-week-13-odds-2026/"],
    ["ESPN UK - tabla NFL (puntos a favor y en contra)", "https://www.espn.co.uk/nfl/table/_/sort/pointsfor"],
    ["BetMGM - props Jazz @ Trail Blazers", "https://sports.betmgm.com/en/blog/nba/jazz-trail-blazers-player-prop-bets-picks-nba-dec-3-jaa/"],
    ["StatMuse - Deni Avdija", "https://www.statmuse.com/nba/ask/avdija-last-10-game"],
    ["StatMuse - Donovan Clingan", "https://statmuse.com/nba/ask/donovan-clingan-stats-last-10-games"],
    ["StatMuse - Keyonte George", "https://statmuse.com/nba/ask/keyonte-george-last-10-games"],
    ["FanDuel Research - Flyers @ Islanders", "https://www.fanduel.com/research/flyers-vs-islanders-prediction-nhl-odds-12-3-2026"],
    ["OPTIMAL - Devils @ Senators", "https://www.optimal-bet.com/nhl/games/9724ecf4-e6b2-4f15-bd9a-153cdd1485cc/devils-at-senators-2026-12-03"],
    ["ESPN - tabla NHL", "https://www.espn.com/nhl/standings/_/view"],
    ["Sports Mole - tabla LaLiga", "https://www.sportsmole.co.uk/football/La-Liga/table.html"],
    ["Sports Mole - tabla Bundesliga", "https://www.sportsmole.co.uk/football/Bundesliga/table.html"],
    ["The Football Faithful - Alaves vs Espanyol", "https://thefootballfaithful.com/deportivo-alaves-vs-espanyol-prediction-odds-04-12-2026/"],
    ["The Football Faithful - Racing vs Deportivo", "https://thefootballfaithful.com/racing-santander-vs-deportivo-a-coruna-prediction-odds-05-12-2026"],
    ["The Football Faithful - Rayo vs Levante", "https://thefootballfaithful.com/rayo-vallecano-vs-levante-prediction-odds-05-12-2026/"],
    ["The Football Faithful - Leverkusen vs Gladbach", "https://thefootballfaithful.com/bayer-04-leverkusen-vs-borussia-monchengladbach-prediction-odds-05-12-2026/"],
    ["The Football Faithful - Leipzig vs Mainz", "https://thefootballfaithful.com/rb-leipzig-vs-fsv-mainz-05-prediction-odds-05-12-2026/"],
    ["The Football Faithful - Augsburg vs Koln", "https://thefootballfaithful.com/fc-augsburg-vs-fc-koln-prediction-odds-05-12-2026/"],
    ["The Football Faithful - Freiburg vs Hoffenheim", "https://thefootballfaithful.com/sc-freiburg-vs-tsg-hoffenheim-prediction-odds-05-12-2026/"],
    ["The Football Faithful - Union Berlin vs HSV", "https://thefootballfaithful.com/fc-union-berlin-vs-hamburger-sv-prediction-odds-05-12-2026/"],
]

if __name__ == "__main__":
    main()
