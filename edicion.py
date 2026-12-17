# ============================================
# EDICION DE PICKLAB
# Edicion: jueves 17 de diciembre de 2026 (NFL semana 15, NHL de hoy, Premier, Serie A y LaLiga)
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

EDICION = "jueves 17 de diciembre"
FECHA_EDICION = "2026-12-17"  # para el historial (AAAA-MM-DD)

sin_comision = motor.sin_comision


def texto_linea(punto):
    if punto == int(punto):
        return str(int(punto))
    return str(punto)

# ---------- NBA: props de esta noche ----------

# Jueves 17 dic (Blazers-Pacers, Mavericks-76ers, Hawks-Nuggets): sin props. Solo aparecio el Over con casa de LeBron
# asistencias 6.5 y no se pudo verificar su game log; los demas precios eran de Kalshi (no es casa) o sin casa.
PROPS_NBA = [
]


# ---------- NFL: props de jugadores ----------
# Mismo formato. Valores: todos los partidos que jugo en 2026 (NFL.com game logs), del mas viejo al mas nuevo.
# Jueves 17 dic: sin props NFL con momio de los dos lados y game logs verificados en esta edicion
PROPS_NFL = [
]

# ---------- Minutos y proyeccion (props) ----------
# MINUTOS: minutos de cada uno de sus ultimos partidos, en el mismo orden que sus valores.
# PROYECCION: ajustes verificados para hoy: {"Jugador": {"min": 37, "factor": 1.05, "texto": "..."}}
MINUTOS = {
}
PROYECCION = {
}


# ---------- Draftea (o cualquier casa con lineas alternas) ----------
#   [jugador, mercado, lado, linea, momio]   ej. ["Jalen Brunson", "Puntos", "Over", 22.5, -250]
DRAFTEA = [
]


# ---------- NFL: semana 15 (jueves 17 a lunes 21 dic) ----------
# Equipo: (partidos jugados, puntos a favor, puntos en contra)
# Tabla despues de la semana 14: nfl-records.com y NFL.com coinciden en los 32 equipos.
NFL_EQUIPOS = {
    "BUF": ("Bills", 13, 390, 281), "NE": ("Patriots", 13, 291, 286), "NYJ": ("Jets", 13, 266, 314),
    "MIA": ("Dolphins", 13, 202, 343), "CIN": ("Bengals", 13, 357, 271), "PIT": ("Steelers", 13, 263, 243),
    "CLE": ("Browns", 13, 255, 259), "BAL": ("Ravens", 13, 297, 353), "JAX": ("Jaguars", 13, 360, 223),
    "HOU": ("Texans", 13, 314, 280), "IND": ("Colts", 13, 268, 331), "TEN": ("Titans", 13, 268, 378),
    "DEN": ("Broncos", 13, 306, 269), "KC": ("Chiefs", 13, 318, 216), "LV": ("Raiders", 13, 309, 381),
    "LAC": ("Chargers", 13, 231, 339), "NYG": ("Giants", 13, 293, 315), "WSH": ("Commanders", 13, 287, 306),
    "DAL": ("Cowboys", 13, 385, 387), "PHI": ("Eagles", 13, 244, 341), "CHI": ("Bears", 13, 357, 264),
    "DET": ("Lions", 13, 374, 295), "MIN": ("Vikings", 13, 254, 201), "GB": ("Packers", 13, 309, 307),
    "CAR": ("Panthers", 13, 361, 354), "TB": ("Buccaneers", 13, 296, 291), "NO": ("Saints", 13, 279, 361),
    "ATL": ("Falcons", 13, 240, 333), "SF": ("49ers", 13, 396, 258), "SEA": ("Seahawks", 13, 314, 215),
    "LAR": ("Rams", 13, 296, 244), "ARI": ("Cardinals", 13, 247, 388),
}

# visitante, local, spread del local, momio visitante, momio local, total, over, under, hora UTC, neutral, casa
# Consenso de VegasInsider (16 dic, 7:48 pm), spread y total con momio de los dos lados.
CASA_NFL = "Consenso VegasInsider"
NFL_PARTIDOS = [
    ("SF", "LAC", 10.5, -106, -114, 50.5, -114, -106, "2026-12-18T01:15:00Z", False),
    ("SEA", "PHI", 11.5, -108, -111, 38.5, -115, -105, "2026-12-19T22:00:00Z", False),
    ("CHI", "BUF", -3, -114, -105, 56.5, -117, -102, "2026-12-20T01:20:00Z", False),
    ("CIN", "CAR", 3.5, -113, -106, 55.5, -112, -107, "2026-12-20T18:00:00Z", False),
    ("CLE", "NYG", -3, -121, 101, 41.5, -106, -113, "2026-12-20T18:00:00Z", False),
    ("JAX", "HOU", -3, -121, 101, 42.5, -113, -106, "2026-12-20T18:00:00Z", False),
    ("BAL", "PIT", -2.5, -104, -115, 39.5, -114, -105, "2026-12-20T18:00:00Z", False),
    ("ATL", "WSH", -5.5, -111, -108, 41.5, -107, -112, "2026-12-20T18:00:00Z", False),
    ("MIA", "GB", -13.5, -110, -109, 42.5, -111, -108, "2026-12-20T18:00:00Z", False),
    ("NO", "TB", -6.5, -104, -115, 42.5, -114, -105, "2026-12-20T18:00:00Z", False),
    ("IND", "TEN", 1.5, -106, -113, 48.5, -105, -115, "2026-12-20T18:00:00Z", False),
    ("NYJ", "ARI", 5.5, -105, -114, 43.5, -110, -109, "2026-12-20T21:05:00Z", False),
    ("DEN", "LV", 7, -108, -111, 45.5, -106, -113, "2026-12-20T21:25:00Z", False),
    ("DAL", "LAR", -3.5, -117, -102, 51.5, -112, -107, "2026-12-20T21:25:00Z", False),
    ("DET", "MIN", -4.5, -112, -107, 44.5, -114, -105, "2026-12-21T01:20:00Z", False),
    ("NE", "KC", -10.5, -109, -110, 37.5, -110, -110, "2026-12-22T01:15:00Z", False),
]


# ---------- NHL de hoy: totales ----------
# (partidos, goles a favor, goles en contra)  Hockey-Reference (17 dic)
NHL_EQUIPOS = {
    "OTT": ("Senators", 36, 116, 97), "FLA": ("Panthers", 35, 115, 101), "TB": ("Lightning", 33, 104, 101),
    "MTL": ("Canadiens", 35, 101, 104), "BOS": ("Bruins", 33, 115, 100), "BUF": ("Sabres", 34, 108, 113),
    "TOR": ("Maple Leafs", 35, 103, 117), "DET": ("Red Wings", 33, 85, 105), "CAR": ("Hurricanes", 33, 138, 69),
    "NJ": ("Devils", 34, 141, 97), "NYR": ("Rangers", 35, 99, 108), "NYI": ("Islanders", 34, 98, 99),
    "WSH": ("Capitals", 31, 115, 103), "PHI": ("Flyers", 36, 96, 116), "PIT": ("Penguins", 34, 105, 116),
    "CBJ": ("Blue Jackets", 32, 83, 103), "MIN": ("Wild", 36, 126, 92), "COL": ("Avalanche", 34, 131, 94),
    "DAL": ("Stars", 32, 100, 83), "UTA": ("Mammoth", 36, 120, 122), "NSH": ("Predators", 34, 110, 105),
    "WPG": ("Jets", 36, 111, 114), "STL": ("Blues", 35, 113, 116), "CHI": ("Blackhawks", 34, 83, 132),
    "EDM": ("Oilers", 36, 130, 100), "VGK": ("Golden Knights", 35, 122, 107), "ANA": ("Ducks", 36, 133, 134),
    "SJ": ("Sharks", 38, 110, 145), "SEA": ("Kraken", 32, 109, 114), "CGY": ("Flames", 35, 88, 125),
    "LA": ("Kings", 31, 91, 101), "VAN": ("Canucks", 37, 96, 162),
}

# visitante, local, linea, over, under, hora UTC
# Jueves 17 dic: DraftKings (pagina de momios de ESPN, copia del 16 dic en la noche; lineas comparadas con Covers del 17 dic).
# CBS lista los juegos del 16 dic y ninguno de estos equipos jugo ayer.
CASA_NHL = "DraftKings"
NHL_PARTIDOS = [
    ("LA", "PIT", 6.5, 102, -122, "2026-12-18T00:00:00Z"),
    ("SEA", "CBJ", 6.5, 105, -125, "2026-12-18T00:00:00Z"),
    ("CGY", "TB", 6.5, 110, -130, "2026-12-18T00:00:00Z"),
    ("STL", "BOS", 6.5, -105, -115, "2026-12-18T00:00:00Z"),
    ("DET", "WSH", 6.5, -102, -118, "2026-12-18T00:00:00Z"),
    ("TOR", "NJ", 6.5, -102, -118, "2026-12-18T00:30:00Z"),
    ("DAL", "EDM", 5.5, -108, -112, "2026-12-18T01:00:00Z"),
    ("CAR", "UTA", 6.5, -112, -108, "2026-12-18T02:00:00Z"),
]


# ---------- Futbol: totales ----------
# Formato: (partidos, goles a favor, goles en contra); partidos: (local, visitante, linea, over, under, hora UTC, casa)
# Premier (jornada 16): momios de bet365 en Covers, tabla de footballwebpages (14 dic). Chelsea-Aston Villa (lunes) sin momio.
# Serie A (jornada 16): tabla de bloooog.it; LaLiga (jornada 17): tabla de Sky Sports (14 dic), GD igual a la de SNA.
# OJO: los totales de Serie A y LaLiga son de SportsLine, que trae los dos lados pero NO dice la casa.
# Sirven para analizar; si alguno pasa las reglas hay que confirmarlo en una casa con nombre antes de publicarlo.
EPL_EQUIPOS = {
    "Arsenal": (15, 25, 12), "Man City": (15, 30, 20), "Brighton": (15, 28, 11), "Liverpool": (15, 21, 15),
    "Brentford": (15, 28, 13), "Hull City": (15, 21, 14), "Leeds": (15, 19, 12), "Chelsea": (15, 30, 27),
    "Aston Villa": (15, 27, 23), "Newcastle": (15, 21, 20), "Bournemouth": (15, 21, 21), "Tottenham": (15, 16, 15),
    "Everton": (15, 17, 21), "Nottm Forest": (15, 15, 20), "Coventry": (15, 16, 33), "Fulham": (15, 15, 20),
    "Sunderland": (15, 12, 23), "Ipswich": (15, 18, 31), "Man United": (15, 19, 32), "Crystal Palace": (15, 20, 36),
}
EPL_PARTIDOS = [
    ("Brentford", "Newcastle", 2.5, -162, 130, "2026-12-19T12:30:00Z", "bet365"),
    ("Bournemouth", "Coventry", 3.5, 138, -175, "2026-12-19T15:00:00Z", "bet365"),
    ("Leeds", "Fulham", 2.5, 100, -125, "2026-12-19T15:00:00Z", "bet365"),
    ("Man City", "Hull City", 3.5, 100, -125, "2026-12-19T15:00:00Z", "bet365"),
    ("Liverpool", "Tottenham", 2.5, -162, 130, "2026-12-19T17:30:00Z", "bet365"),
    ("Brighton", "Ipswich", 3.5, 138, -175, "2026-12-20T14:00:00Z", "bet365"),
    ("Nottm Forest", "Everton", 2.5, 110, -137, "2026-12-20T14:00:00Z", "bet365"),
    ("Sunderland", "Crystal Palace", 2.5, 100, -125, "2026-12-20T14:00:00Z", "bet365"),
    ("Arsenal", "Man United", 3.5, 110, -137, "2026-12-20T16:30:00Z", "bet365"),
]
SERIEA_EQUIPOS = {
    "Lazio": (15, 34, 13), "Inter": (15, 43, 24), "AC Milan": (15, 31, 15), "Roma": (15, 41, 14), "Como": (15, 25, 13),
    "Frosinone": (15, 35, 26), "Juventus": (15, 24, 17), "Bologna": (15, 19, 17), "Atalanta": (15, 28, 27),
    "Napoli": (15, 20, 16), "Genoa": (15, 15, 25), "Cagliari": (15, 11, 21), "Torino": (15, 21, 25),
    "Monza": (15, 24, 30), "Lecce": (15, 14, 28), "Fiorentina": (15, 20, 31), "Sassuolo": (15, 18, 33),
    "Parma": (15, 11, 26), "Venezia": (15, 10, 26), "Udinese": (15, 16, 33),
}
SERIEA_PARTIDOS = [
    ("Frosinone", "Lazio", 3.5, -118, -106, "2026-12-18T17:30:00Z"),
    ("Lecce", "Inter", 3.5, -102, -123, "2026-12-18T19:45:00Z"),
    ("Sassuolo", "Parma", 2.5, -121, -104, "2026-12-19T14:00:00Z"),
    ("AC Milan", "Como", 2.5, -139, 106, "2026-12-19T17:00:00Z"),
    ("Roma", "Juventus", 2.5, -142, 111, "2026-12-19T19:45:00Z"),
    ("Torino", "Cagliari", 2.5, 107, -138, "2026-12-20T14:00:00Z"),
    ("Venezia", "Monza", 2.5, -124, -105, "2026-12-20T14:00:00Z"),
    ("Atalanta", "Napoli", 3.5, 115, -150, "2026-12-20T19:45:00Z"),
]
LALIGA_EQUIPOS = {
    "Barcelona": (17, 68, 18), "Real Madrid": (17, 44, 14), "Atletico Madrid": (17, 37, 22), "Betis": (16, 28, 23),
    "Sevilla": (16, 28, 23), "Real Sociedad": (17, 28, 34), "Athletic Club": (16, 26, 17), "Villarreal": (16, 26, 20),
    "Alaves": (16, 25, 24), "Racing Santander": (16, 25, 36), "Deportivo": (16, 20, 24), "Osasuna": (16, 16, 29),
    "Espanyol": (16, 17, 17), "Rayo Vallecano": (16, 18, 30), "Valencia": (16, 15, 23), "Celta": (16, 14, 19),
    "Levante": (16, 22, 30), "Getafe": (16, 8, 26), "Elche": (16, 17, 26), "Malaga": (16, 13, 40),
}
LALIGA_PARTIDOS = [
    ("Sevilla", "Racing Santander", 3.5, 115, -148, "2026-12-19T13:00:00Z"),
    ("Valencia", "Espanyol", 2.5, 109, -139, "2026-12-19T15:15:00Z"),
    ("Osasuna", "Villarreal", 2.5, -135, 108, "2026-12-19T17:30:00Z"),
    ("Barcelona", "Real Sociedad", 4.5, -115, -111, "2026-12-19T20:00:00Z"),
    ("Rayo Vallecano", "Malaga", 2.5, -152, 120, "2026-12-20T13:00:00Z"),
    ("Celta", "Atletico Madrid", 2.5, -107, -121, "2026-12-20T15:15:00Z"),
    ("Getafe", "Levante", 2.5, 115, -149, "2026-12-20T17:30:00Z"),
    ("Alaves", "Elche", 2.5, -116, -110, "2026-12-20T17:30:00Z"),
    ("Deportivo", "Real Madrid", 3.5, -117, -111, "2026-12-20T20:00:00Z"),
]
BUNDES_EQUIPOS = {}
BUNDES_PARTIDOS = []
UCL_EQUIPOS = {}
UCL_PARTIDOS = []


# ---------- Ultimo enfrentamiento ----------
# marcador: [[visitante, puntos], [local, puntos]]  -  solo datos verificados con 2 fuentes.
BR = "https://www.basketball-reference.com/boxscores/"
CBS = "https://www.cbssports.com/nfl/gametracker/boxscore/"
ULTIMO_DUELO = {
    "nfl_DET_MIN": {"fecha": "2026-11-01", "liga": "NFL 2026", "marcador": [["Vikings", 15], ["Lions", 19]],
                    "detalle": "En Detroit, semana 8", "fuente": "https://www.espn.com/nfl/game/_/gameId/401873030/vikings-lions"},
    "nfl_DEN_LV": {"fecha": "2026-11-22", "liga": "NFL 2026", "marcador": [["Raiders", 24], ["Broncos", 38]],
                   "detalle": "En Denver, semana 11"},
}

# Ultimo partido de cada jugador contra el rival de hoy: pts, reb, ast, tri (triples metidos), min (minutos)
# Jueves 17 dic: sin props, no aplica.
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
    "nfl_NE_KC": [ajuste("Chiefs", 0.01, "Drake Maye (QB de NE) sigue fuera por perone fracturado; DeVito lleva 3 aperturas y trae dolor de costillas (SBR, Predictem)"),
                  ajuste("Under", 0.01, "Patriots sin su QB titular: menos puntos esperados")],
    "nfl_NO_TB": [ajuste("Buccaneers", 0.01, "Tyler Shough (QB de NO) fuera por el hombro (SBR, Yahoo)"),
                  ajuste("Under", 0.01, "Saints sin su QB titular: menos puntos esperados")],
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
                        (", partidos via StatMuse / ESPN game logs" if grupo == "NBA" else ", partidos via NFL.com"),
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
    for fila in NFL_PARTIDOS:
        vis, loc, spread_loc, m_vis, m_loc, total, m_over, m_under, fecha, neutral = fila[:10]
        casa = fila[10] if len(fila) > 10 else CASA_NFL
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
                        m_over, p_over_m, p_over, muestra, expl, {"lado": "Over"}, casa)
        b = pick_equipo(evento, "NFL", "NFL", partido, fecha, "Totales", "Total de puntos", "Under " + texto_linea(total),
                        m_under, p_under_m, 1 - p_over, muestra, expl, {"lado": "Under"}, casa)
        salida.append(mejor_de(a, b))

        # Sin momio de los dos lados del spread, no se evalua el spread
        if m_vis is None or m_loc is None:
            continue

        p_vis_m, p_loc_m = sin_comision(m_vis, m_loc)
        p_loc = motor.normal_mayor(-spread_loc, margen, 13.5)
        s_loc = ("+" if spread_loc > 0 else "") + texto_linea(spread_loc)
        s_vis = ("+" if -spread_loc > 0 else "") + texto_linea(-spread_loc)
        expl = "Proyectamos que " + nl + " termine con margen de " + ("+" if margen > 0 else "") + str(round(margen, 1)) + " puntos"
        a = pick_equipo(evento, "NFL", "NFL", partido, fecha, "Spreads", "Spread", nl + " " + s_loc, m_loc, p_loc_m, p_loc,
                        muestra, expl, {"equipo_pick": nl, "rival_pick": nv}, casa)
        b = pick_equipo(evento, "NFL", "NFL", partido, fecha, "Spreads", "Spread", nv + " " + s_vis, m_vis, p_vis_m, 1 - p_loc,
                        muestra, expl, {"equipo_pick": nv, "rival_pick": nl}, casa)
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
    "Premier League": (EPL_EQUIPOS, EPL_PARTIDOS, "epl", "soccer_epl", "bet365"),
    "Serie A": (SERIEA_EQUIPOS, SERIEA_PARTIDOS, "seriea", "soccer_italy_serie_a", "SportsLine (casa no indicada)"),
    "LaLiga": (LALIGA_EQUIPOS, LALIGA_PARTIDOS, "laliga", "soccer_spain_la_liga", "SportsLine (casa no indicada)"),
    "Bundesliga": (BUNDES_EQUIPOS, BUNDES_PARTIDOS, "bundes", "soccer_germany_bundesliga", "Mejor precio UK"),
    "Champions League": (UCL_EQUIPOS, UCL_PARTIDOS, "ucl", "soccer_uefa_champs_league", "Varias casas"),
}


def picks_futbol(liga, equipos, partidos, prefijo, casa):
    prom = sum(e[1] for e in equipos.values()) / sum(e[0] for e in equipos.values())
    salida = []
    casa_liga = casa
    for fila in partidos:
        loc, vis, total, m_over, m_under, fecha = fila[:6]
        casa = fila[6] if len(fila) > 6 else casa_liga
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


NOTA = ("Edicion del " + EDICION + " (a mano, sin la API): semana 15 de la NFL (16 partidos, consenso de VegasInsider), "
        "8 totales NHL de hoy (DraftKings), Premier (9 partidos, bet365), Serie A (8) y LaLiga (9) con totales de SportsLine, "
        "que no dice la casa. Mahomes (muslo) espera jugar el lunes y Trevor Lawrence sigue en protocolo de conmocion. "
        "No entraron: props NBA (sin momio de casa o sin game log verificado), Bundesliga, Champions, Liga MX, UFC y tenis. "
        "Los momios cambian: revisa tu casa antes de apostar. "
        "Solo se publica con 55% o mas, 3% o mas de ventaja y nivel A o B.")

FUENTES = [
    ["VegasInsider - momios NFL semana 15", "https://www.vegasinsider.com/nfl/nfl-week-15-odds-2026/"],
    ["NFL.com - tabla 2026", "https://www.nfl.com/standings/league/2026/reg"],
    ["NFL Records - tabla semana 14", "https://nfl-records.com/standings/"],
    ["SportsbookReview - lesiones semana 15", "https://www.sportsbookreview.com/picks/nfl/injury-report-injuries-betting-impact-week-15-2026/"],
    ["Yahoo - lesiones NFL 17 dic", "https://sports.yahoo.com/nfl/articles/trevor-lawrence-jeremiyah-love-5-133000885.html"],
    ["Predictem - Patriots @ Chiefs", "https://www.predictem.com/nfl/patriots-at-chiefs-odds-nfl-pick-for-mnf-week-15/"],
    ["ESPN - Lions 19-15 Vikings (1 nov)", "https://www.espn.com/nfl/game/_/gameId/401873030/vikings-lions"],
    ["ESPN - momios NHL (DraftKings)", "https://www.espn.com/nhl/odds/_/isEmbedded/true"],
    ["Covers - momios NHL 17 dic", "https://www.covers.com/sport/hockey/nhl/odds"],
    ["Hockey-Reference - tabla NHL", "https://www.hockey-reference.com/leagues/NHL_2027_standings.html"],
    ["Covers - momios Premier (bet365)", "https://www.covers.com/sport/soccer/premier-league/odds"],
    ["Football Web Pages - Premier League", "https://www.footballwebpages.co.uk/premier-league"],
    ["SNA - horarios Premier 19-21 dic", "https://sportnewsafrica.com/en/news/premier-league-fixtures-weekend-schedule-and-kick-off-times-19-21-december-2026/"],
    ["SportsLine - Serie A", "https://www.sportsline.com/serie-a/odds/"],
    ["Bloooog - tabla Serie A jornada 15", "https://www.bloooog.it/2026/12/12/serie-a-2026-2027-15a-giornata-risultati-classifica-marcatori-tabellini-e-statistiche/"],
    ["SportsLine - LaLiga", "https://www.sportsline.com/laliga/odds/?sc=o"],
    ["Sky Sports - tabla LaLiga", "https://www.skysports.com/football/deportivo-la-coruna-vs-real-madrid/table/7368691643175320232"],
    ["SNA - LaLiga (tabla y partidos)", "https://sportnewsafrica.com/en/fixtures/laliga/"],
    ["Dimers - props NBA 17 dic (no usados)", "https://www.dimers.com/nba/news/nba-player-props-12-17-2026-ac"],
]

if __name__ == "__main__":
    main()
