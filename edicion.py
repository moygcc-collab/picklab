# ============================================
# EDICION DE PICKLAB
# Edicion: jueves 10 de diciembre de 2026 (NFL semana 14, props NBA y NHL de hoy, Premier y Serie A)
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

EDICION = "jueves 10 de diciembre"
FECHA_EDICION = "2026-12-10"  # para el historial (AAAA-MM-DD)

sin_comision = motor.sin_comision


def texto_linea(punto):
    if punto == int(punto):
        return str(int(punto))
    return str(punto)

# ---------- NBA: props de esta noche ----------

# Jueves 10 dic: no encontramos props con momio de los dos lados (solo un lado), asi que el motor usa la
# probabilidad con comision (mas conservador). Fuera: Booker (faltan minutos de 2 partidos), Flagg (ESPN y FanDuel
# no cuadran) y Siakam (la fuente no dice la casa). Valores: ultimos 10 de ESPN game logs (del mas viejo al mas nuevo).
# Ninguno juega segunda noche seguida (ninguno jugo el 9 dic).
P_OKC_PHX = ("okc_phx", "Thunder @ Suns", "2026-12-11T02:00:00Z")
P_CLE_MIA = ("cle_mia", "Cavaliers @ Heat", "2026-12-11T00:30:00Z")
P_HOU_LAC = ("hou_lac", "Rockets @ Clippers", "2026-12-11T03:30:00Z")
SGA_PTS = [40, 37, 34, 40, 38, 32, 31, 31, 33, 23]
SGA_MIN = [39, 30, 36, 37, 38, 37, 35, 36, 36, 38]
HARDEN_TRI = [5, 2, 2, 3, 7, 3, 1, 2, 4, 4]
HARDEN_MIN = [33, 35, 34, 36, 40, 37, 36, 34, 32, 35]
AMEN_AST = [3, 7, 3, 0, 5, 4, 5, 2, 1, 4]
AMEN_MIN = [41, 29, 31, 26, 28, 36, 26, 39, 36, 31]
PROPS_NBA = [
    ["Shai Gilgeous-Alexander", "Thunder", P_OKC_PHX, "Puntos", 30.5, None, -105, "theScore Bet", "Covers", SGA_PTS],
    ["James Harden", "Cavaliers", P_CLE_MIA, "Triples", 2.5, -104, None, "FanDuel", "FanDuel Research", HARDEN_TRI],
    ["Amen Thompson", "Rockets", P_HOU_LAC, "Asistencias", 3.5, 120, None, "DraftKings", "Dimers", AMEN_AST],
]


# ---------- NFL: props de jugadores ----------
# Mismo formato. Valores: todos los partidos que jugo en 2026 (NFL.com game logs), del mas viejo al mas nuevo.
# Jueves 10 dic: sin props NFL con momio de los dos lados y game logs verificados en esta edicion
PROPS_NFL = [
]

# ---------- Minutos y proyeccion (props) ----------
# MINUTOS: minutos de cada uno de sus ultimos partidos, en el mismo orden que sus valores.
# PROYECCION: ajustes verificados para hoy: {"Jugador": {"min": 37, "factor": 1.05, "texto": "..."}}
MINUTOS = {
    "Shai Gilgeous-Alexander": SGA_MIN, "James Harden": HARDEN_MIN, "Amen Thompson": AMEN_MIN,
}
PROYECCION = {
}


# ---------- Draftea (o cualquier casa con lineas alternas) ----------
#   [jugador, mercado, lado, linea, momio]   ej. ["Jalen Brunson", "Puntos", "Over", 22.5, -250]
DRAFTEA = [
]


# ---------- NFL: semana 14 (jueves 10 a lunes 14 dic) ----------
# Equipo: (partidos jugados, puntos a favor, puntos en contra)
# Tabla de ESPN UK (antes del domingo 6 dic) + marcadores del domingo (CBS, ESPN, NFL.com) + MNF: Seahawks 36 - 10 Cowboys (ESPN, Fox Sports).
NFL_EQUIPOS = {
    "BUF": ("Bills", 12, 350, 244), "MIA": ("Dolphins", 12, 179, 314), "NE": ("Patriots", 12, 282, 276),
    "NYJ": ("Jets", 12, 244, 290), "CLE": ("Browns", 12, 228, 246), "PIT": ("Steelers", 12, 254, 216),
    "BAL": ("Ravens", 12, 265, 320), "CIN": ("Bengals", 12, 327, 251), "TEN": ("Titans", 12, 244, 347),
    "IND": ("Colts", 12, 241, 331), "HOU": ("Texans", 12, 295, 258), "JAX": ("Jaguars", 12, 333, 214),
    "LAC": ("Chargers", 12, 190, 321), "DEN": ("Broncos", 12, 282, 247), "KC": ("Chiefs", 12, 298, 186),
    "LV": ("Raiders", 12, 291, 340), "PHI": ("Eagles", 12, 244, 314), "WSH": ("Commanders", 12, 265, 287),
    "NYG": ("Giants", 12, 283, 277), "DAL": ("Cowboys", 13, 385, 387), "MIN": ("Vikings", 12, 244, 192),
    "GB": ("Packers", 12, 272, 267), "CHI": ("Bears", 12, 328, 241), "DET": ("Lions", 12, 343, 271),
    "ATL": ("Falcons", 12, 227, 306), "NO": ("Saints", 12, 244, 309), "TB": ("Buccaneers", 12, 263, 259),
    "CAR": ("Panthers", 12, 309, 319), "ARI": ("Cardinals", 13, 247, 388), "SEA": ("Seahawks", 12, 276, 205),
    "LAR": ("Rams", 12, 284, 217), "SF": ("49ers", 12, 369, 246),
}

# visitante, local, spread del local, momio visitante, momio local, total, over, under, hora UTC, neutral, casa
# Consenso de VegasInsider (9 dic, 6:07 pm ET), spread y total con momio de los dos lados.
CASA_NFL = "Consenso VegasInsider"
NFL_PARTIDOS = [
    ("MIN", "NE", 4.5, -115, -104, 39.5, -115, -104, "2026-12-11T01:15:00Z", False),
    ("ATL", "CLE", -3, 101, -121, 35.5, -113, -106, "2026-12-13T18:00:00Z", False),
    ("CHI", "MIA", 15.5, -110, -109, 40.5, -113, -106, "2026-12-13T18:00:00Z", False),
    ("HOU", "WSH", 3, -110, -109, 44.5, -113, -106, "2026-12-13T18:00:00Z", False),
    ("IND", "PHI", -2.5, -112, -107, 41.5, -115, -105, "2026-12-13T18:00:00Z", False),
    ("NO", "CAR", -5.5, -111, -108, 45.5, -113, -106, "2026-12-13T18:00:00Z", False),
    ("TB", "BAL", -2.5, -111, -108, 43.5, -107, -112, "2026-12-13T18:00:00Z", False),
    ("TEN", "DET", -9.5, -108, -111, 54.5, -111, -108, "2026-12-13T18:00:00Z", False),
    ("KC", "CIN", 2.5, -120, 100, 46.5, -117, -102, "2026-12-13T18:00:00Z", False),
    ("DEN", "NYJ", 3, -102, -117, 42.5, -116, -103, "2026-12-13T18:00:00Z", False),
    ("LAC", "LV", -3, -117, -102, 43.5, -104, -115, "2026-12-13T21:05:00Z", False),
    ("NYG", "SEA", -7.5, -116, -104, 40.5, -105, -115, "2026-12-13T21:25:00Z", False),
    ("LAR", "SF", -5.5, -106, -114, 46.5, -115, -104, "2026-12-13T21:25:00Z", False),
    ("BUF", "GB", 2.5, -114, -105, 49.5, -114, -106, "2026-12-14T01:20:00Z", False),
    ("PIT", "JAX", -6.5, -107, -112, 38.5, -109, -110, "2026-12-15T01:15:00Z", False),
]


# ---------- NHL de hoy: totales ----------
# (partidos, goles a favor, goles en contra)  ESPN standings (10 dic, ya con los juegos del 9 dic)
NHL_EQUIPOS = {
    "BOS": ("Bruins", 29, 102, 87), "BUF": ("Sabres", 30, 96, 102), "DET": ("Red Wings", 30, 74, 95),
    "FLA": ("Panthers", 31, 102, 89), "MTL": ("Canadiens", 32, 89, 97), "OTT": ("Senators", 33, 108, 90),
    "TB": ("Lightning", 29, 93, 86), "TOR": ("Maple Leafs", 32, 94, 107), "CAR": ("Hurricanes", 30, 123, 64),
    "CBJ": ("Blue Jackets", 28, 71, 84), "NJ": ("Devils", 32, 134, 91), "NYI": ("Islanders", 30, 88, 86),
    "NYR": ("Rangers", 31, 87, 97), "PHI": ("Flyers", 33, 84, 111), "PIT": ("Penguins", 31, 97, 111),
    "WSH": ("Capitals", 28, 104, 99), "CHI": ("Blackhawks", 32, 80, 120), "COL": ("Avalanche", 31, 124, 86),
    "DAL": ("Stars", 30, 91, 76), "MIN": ("Wild", 33, 116, 82), "NSH": ("Predators", 31, 100, 94),
    "STL": ("Blues", 31, 105, 96), "UTA": ("Mammoth", 32, 105, 115), "WPG": ("Jets", 33, 103, 108),
    "ANA": ("Ducks", 32, 119, 123), "CGY": ("Flames", 32, 82, 115), "EDM": ("Oilers", 33, 125, 95),
    "LA": ("Kings", 28, 87, 90), "SJ": ("Sharks", 35, 96, 138), "SEA": ("Kraken", 29, 96, 103),
    "VAN": ("Canucks", 33, 88, 146), "VGK": ("Golden Knights", 32, 114, 94),
}

# visitante, local, linea, over, under, hora UTC
# Jueves 10 dic: totales de DraftKings (SportsbookReview). Ningun equipo jugo el 9 dic (no hay segunda noche seguida).
CASA_NHL = "DraftKings"
NHL_PARTIDOS = [
    ("PIT", "FLA", 6.5, -110, -110, "2026-12-11T00:00:00Z"),
    ("CGY", "NYI", 6.5, 114, -135, "2026-12-11T00:00:00Z"),
    ("VGK", "OTT", 5.5, -125, 105, "2026-12-11T00:00:00Z"),
    ("EDM", "BUF", 6.5, -102, -118, "2026-12-11T00:00:00Z"),
    ("BOS", "TB", 5.5, -125, 105, "2026-12-11T00:00:00Z"),
    ("MIN", "CBJ", 5.5, -125, 105, "2026-12-11T00:00:00Z"),
    ("CHI", "WPG", 6.5, 114, -135, "2026-12-11T00:00:00Z"),
    ("ANA", "MTL", 6.5, -135, 114, "2026-12-11T00:00:00Z"),
    ("STL", "UTA", 6.5, -102, -118, "2026-12-11T02:00:00Z"),
    ("NSH", "VAN", 6.5, -108, -112, "2026-12-11T02:00:00Z"),
    ("WSH", "SEA", 6.5, -122, 102, "2026-12-11T02:30:00Z"),
]


# ---------- Futbol: totales ----------
# Formato: (partidos, goles a favor, goles en contra); partidos: (local, visitante, linea, over, under, hora UTC, casa)
# Premier y Serie A: momios de bet365 (SportsLine), tablas de footballwebpages + VAVEL (coinciden).
# Fuera: Hull-Tottenham (sin casa con nombre), Udinese-Frosinone y Atalanta-Genoa (no se confirmo quien es local),
# LaLiga (solo "mejor precio" sin casa: infla la ventaja) y Bundesliga (lineas 3.5 raras, sin casa con nombre).
EPL_EQUIPOS = {
    "Arsenal": (14, 21, 11), "Man City": (14, 27, 17), "Liverpool": (14, 21, 15), "Brighton": (14, 26, 10),
    "Leeds": (14, 19, 12), "Brentford": (14, 26, 13), "Chelsea": (14, 27, 24), "Bournemouth": (14, 20, 17),
    "Hull City": (14, 19, 14), "Tottenham": (14, 16, 13), "Aston Villa": (14, 21, 23), "Newcastle": (14, 18, 20),
    "Everton": (14, 16, 19), "Coventry": (14, 16, 27), "Nottm Forest": (14, 13, 18), "Fulham": (14, 15, 18),
    "Ipswich": (14, 18, 28), "Sunderland": (14, 10, 21), "Man United": (14, 18, 30), "Crystal Palace": (14, 18, 35),
}
EPL_PARTIDOS = [
    ("Fulham", "Brentford", 2.5, -138, 110, "2026-12-12T15:00:00Z", "bet365"),
    ("Ipswich", "Newcastle", 2.5, -150, 120, "2026-12-12T15:00:00Z", "bet365"),
    ("Liverpool", "Leeds", 2.5, -138, 110, "2026-12-12T15:00:00Z", "bet365"),
    ("Man City", "Chelsea", 2.5, -225, 175, "2026-12-12T17:30:00Z", "bet365"),
    ("Arsenal", "Bournemouth", 2.5, -125, 100, "2026-12-13T14:00:00Z", "bet365"),
    ("Brighton", "Everton", 2.5, -138, 110, "2026-12-13T14:00:00Z", "bet365"),
    ("Sunderland", "Nottm Forest", 2.5, 138, -175, "2026-12-13T14:00:00Z", "bet365"),
    ("Coventry", "Aston Villa", 2.5, -163, 130, "2026-12-13T16:30:00Z", "bet365"),
    ("Crystal Palace", "Man United", 2.5, -188, 150, "2026-12-13T19:00:00Z", "bet365"),
]
SERIEA_EQUIPOS = {
    "Lazio": (14, 32, 12), "Roma": (14, 40, 12), "AC Milan": (14, 30, 14), "Inter": (14, 40, 21), "Como": (14, 23, 12),
    "Juventus": (14, 23, 15), "Frosinone": (14, 32, 24), "Bologna": (14, 18, 15), "Napoli": (14, 19, 15),
    "Atalanta": (14, 25, 27), "Genoa": (14, 15, 22), "Cagliari": (14, 11, 21), "Torino": (14, 18, 22),
    "Lecce": (14, 14, 27), "Monza": (14, 22, 29), "Fiorentina": (14, 20, 30), "Venezia": (14, 10, 26),
    "Sassuolo": (14, 17, 33), "Udinese": (14, 14, 30), "Parma": (14, 10, 26),
}
SERIEA_PARTIDOS = [
    ("Cagliari", "Venezia", 2.5, 100, -125, "2026-12-12T14:00:00Z", "bet365"),
    ("Lecce", "Sassuolo", 2.5, -125, 100, "2026-12-12T17:00:00Z", "bet365"),
    ("Como", "Bologna", 2.5, -125, 100, "2026-12-12T19:45:00Z", "bet365"),
    ("Lazio", "Roma", 2.5, -163, 130, "2026-12-13T11:30:00Z", "bet365"),
    ("Inter", "Torino", 2.5, -250, 200, "2026-12-13T14:00:00Z", "bet365"),
    ("Parma", "Fiorentina", 2.5, -138, 110, "2026-12-13T17:00:00Z", "bet365"),
    ("Napoli", "AC Milan", 2.5, -125, 100, "2026-12-13T19:45:00Z", "bet365"),
    ("Juventus", "Monza", 2.5, -138, 110, "2026-12-14T19:45:00Z", "bet365"),
]
LALIGA_EQUIPOS = {}
LALIGA_PARTIDOS = []
BUNDES_EQUIPOS = {}
BUNDES_PARTIDOS = []
UCL_EQUIPOS = {}
UCL_PARTIDOS = []


# ---------- Ultimo enfrentamiento ----------
# marcador: [[visitante, puntos], [local, puntos]]  -  solo datos verificados con 2 fuentes.
BR = "https://www.basketball-reference.com/boxscores/"
CBS = "https://www.cbssports.com/nfl/gametracker/boxscore/"
ULTIMO_DUELO = {
    "nfl_LAR_SF": {"fecha": "2026-09-10", "liga": "NFL 2026", "marcador": [["Rams", 7], ["49ers", 27]],
                   "detalle": "Semana 1 en Melbourne", "fuente": "https://www.espn.com/nfl/recap/_/gameId/401872657"},
    "nhl_EDM_BUF": {"fecha": "2026-12-01", "liga": "NHL 2026-27", "marcador": [["Oilers", 3], ["Sabres", 2]],
                    "detalle": "Oilers ganaron en shootout",
                    "fuente": "https://fantasydata.com/nhl/boxscore/25897-buffalo-sabres-vs-edmonton-oilers-dec-1-2026"},
    "nhl_CHI_WPG": {"fecha": "2026-11-30", "liga": "NHL 2026-27", "marcador": [["Blackhawks", 3], ["Jets", 2]],
                    "fuente": "https://www.castanet.net/news/Hockey/639602/Surging-Blackhawks-ground-Jets-3-2-for-sixth-straight-win"},
    "nhl_STL_UTA": {"fecha": "2026-11-12", "liga": "NHL 2026-27", "marcador": [["Blues", 1], ["Mammoth", 0]],
                    "detalle": "En Utah, Blues ganaron en shootout",
                    "fuente": "https://www.deseret.com/sports/2026/11/13/utah-mammoth-lose-1-0-to-st-louis-blues-in-shootout/"},
    "nhl_VGK_OTT": {"fecha": "2026-10-27", "liga": "NHL 2026-27", "marcador": [["Senators", 1], ["Golden Knights", 4]],
                    "detalle": "En Las Vegas",
                    "fuente": "https://www.fox5vegas.com/2026/10/28/raphael-lavoie-scores-his-1st-nhl-goal-golden-knights-beat-senators-4-1/"},
    "nhl_PIT_FLA": {"fecha": "2026-10-22", "liga": "NHL 2026-27", "marcador": [["Penguins", 4], ["Panthers", 0]],
                    "fuente": "https://thehockeynews.com/nhl/pittsburgh-penguins/game-day/takeaways-penguins-deliver-near-perfect-60-minute-effort-in-4-0-win-over-panthers-to-snap-four-game-losing-streak"},
    "nhl_MIN_CBJ": {"fecha": "2026-10-18", "liga": "NHL 2026-27", "marcador": [["Wild", 2], ["Blue Jackets", 1]],
                    "fuente": "https://www.ksl.com/article/51637929/kaprizov-wallstedt-carry-the-wild-past-the-blue-jackets-2-1"},
}

# Ultimo partido de cada jugador contra el rival de hoy: pts, reb, ast, tri (triples metidos), min (minutos)
# Jueves 10 dic: solo encontramos una fuente por jugador (game log de ESPN), asi que no se ponen.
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
    "nfl_MIN_NE": [ajuste("Vikings", 0.02, "Drake Maye (QB de NE) fuera por perone fracturado; abre Tommy DeVito (NFL.com, CBS)"),
                   ajuste("Under", 0.01, "Patriots sin su QB titular: menos puntos esperados")],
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
    "Serie A": (SERIEA_EQUIPOS, SERIEA_PARTIDOS, "seriea", "soccer_italy_serie_a", "bet365"),
    "LaLiga": (LALIGA_EQUIPOS, LALIGA_PARTIDOS, "laliga", "soccer_spain_la_liga", "Mejor precio UK"),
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


NOTA = ("Edicion del " + EDICION + " (a mano, sin la API): NFL semana 14 completa de jueves a lunes (spread y total con "
        "consenso de VegasInsider del 9 dic), 3 props NBA de hoy (solo un lado del momio), 11 totales NHL de hoy (DraftKings), "
        "9 partidos de Premier y 8 de Serie A del fin de semana (bet365). Drake Maye (NE) esta fuera para el TNF. "
        "LaLiga y Bundesliga no entraron: no encontramos momios de una casa con nombre. "
        "Los momios cambian: revisa tu casa antes de apostar. "
        "Solo se publica con 55% o mas, 3% o mas de ventaja y nivel A o B.")

FUENTES = [
    ["VegasInsider - momios NFL semana 14", "https://www.vegasinsider.com/nfl/nfl-week-14-odds-2026/"],
    ["ESPN - Seahawks 36-10 Cowboys", "https://www.espn.com/nfl/recap?gameId=401873108"],
    ["Fox Sports - box score Cowboys @ Seahawks", "https://www.foxsports.com/nfl/week-13-dallas-cowboys-vs-seattle-seahawks-dec-07-2026-game-boxscore-11310"],
    ["NFL.com - reporte de lesiones semana 14", "https://www.nfl.com/news/nfl-week-14-injury-report-2026-season"],
    ["CBS Sports - lesiones semana 14", "https://www.cbssports.com/nfl/news/nfl-week-14-injuries-update-on-jahmyr-gibbs-joe-burrow-cam-skattebo-more/"],
    ["ESPN UK - tabla NFL", "https://www.espn.co.uk/nfl/table/_/group/league"],
    ["49ers.com - 49ers 27-7 Rams", "https://www.49ers.com/news/49ers-open-2026-with-27-7-win-over-rams-in-melbourne-takeaways-from-larvssf"],
    ["Covers - Thunder @ Suns props", "https://www.covers.com/sport/basketball/nba/matchup/396510/picks"],
    ["FanDuel Research - props NBA 10 dic", "https://www.fanduel.com/research/nba-props-today-prop-bets-thursday-dec-10"],
    ["Dimers - props NBA 10 dic", "https://www.dimers.com/nba/news/nba-player-props-12-10-2026-ac"],
    ["ESPN - game log Shai Gilgeous-Alexander", "https://africa.espn.com/nba/player/gamelog/_/id/4278073/shai-gilgeous-alexander"],
    ["ESPN - game log James Harden", "https://www.espn.com/nba/player/gamelog/_/id/3992"],
    ["ESPN - game log Amen Thompson", "https://www.espn.com/nba/player/gamelog/_/id/4684740"],
    ["SportsbookReview - totales NHL (DraftKings)", "https://www.sportsbookreview.com/betting-odds/nhl-hockey/totals/full-game"],
    ["ESPN - previa NHL 10 dic", "https://www.espn.com/nhl/story/_/id/50733011/nhl-2026-27-tonight-games-schedule-matchups-stats-top-players-betting"],
    ["ESPN - tabla NHL", "https://www.espn.com/nhl/standings/_/view"],
    ["SportsLine - totales Premier (bet365)", "https://www.sportsline.com/epl/odds/over-under/"],
    ["Football Web Pages - Premier League", "https://www.footballwebpages.co.uk/premier-league/20261212"],
    ["VAVEL - tabla Premier League", "https://www.vavel.com/en-us/data/premier-league/standings/"],
    ["SportsLine - totales Serie A (bet365)", "https://www.sportsline.com/serie-a/odds/over-under/"],
    ["Football Web Pages - Serie A", "https://www.footballwebpages.co.uk/italian-serie-a/20261212"],
    ["VAVEL - tabla Serie A", "https://www.vavel.com/en-us/data/serie-a-calcio/standings/"],
]

if __name__ == "__main__":
    main()
