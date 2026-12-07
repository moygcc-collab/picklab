# ============================================
# EDICION DE PICKLAB
# Edicion: lunes 7 de diciembre de 2026 (MNF, lineas NFL semana 14, props NBA y NHL de hoy, Champions jornada 6)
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

EDICION = "lunes 7 de diciembre"
FECHA_EDICION = "2026-12-07"  # para el historial (AAAA-MM-DD)

sin_comision = motor.sin_comision


def texto_linea(punto):
    if punto == int(punto):
        return str(int(punto))
    return str(punto)

# ---------- NBA: props de esta noche ----------

# Lunes 7 dic: no encontramos props con momio de los dos lados (solo el Over), asi que el motor usa la
# probabilidad con comision (mas conservador). Kalshi (precios en centavos) y Curry (sin jugar desde el 11 nov,
# questionable) no entran. Valores: ultimos 10 de ESPN game logs (del mas viejo al mas nuevo, hasta el 2-3 dic).
P_MIA_IND = ("mia_ind", "Heat @ Pacers", "2026-12-08T00:00:00Z")
P_CHA_TOR = ("cha_tor", "Hornets @ Raptors", "2026-12-08T00:30:00Z")
P_BKN_CHI = ("bkn_chi", "Nets @ Bulls", "2026-12-08T01:00:00Z")
SIAKAM_PTS = [19, 31, 24, 21, 25, 20, 11, 14, 38, 24]
SIAKAM_MIN = [32, 34, 33, 30, 33, 35, 25, 30, 33, 33]
MILLER_REB = [4, 2, 2, 2, 8, 3, 3, 1, 3, 3]
MILLER_MIN = [26, 14, 24, 32, 33, 35, 34, 33, 32, 35]
POELTL_PRA = [17, 17, 10, 22, 22, 28, 28, 16, 21, 31]
POELTL_MIN = [25, 17, 18, 29, 32, 28, 35, 27, 28, 30]
BUZELIS_PTS = [18, 23, 25, 9, 21, 15, 24, 22, 26, 16]
BUZELIS_MIN = [30, 31, 30, 25, 38, 27, 34, 35, 32, 30]
PROPS_NBA = [
    ["Pascal Siakam", "Pacers", P_MIA_IND, "Puntos", 22.5, -110, None, "FanDuel", "BettingPros", SIAKAM_PTS],
    ["Brandon Miller", "Hornets", P_CHA_TOR, "Rebotes", 4.5, 132, None, "FanDuel", "Dimers", MILLER_REB],
    ["Jakob Poeltl", "Raptors", P_CHA_TOR, "Pts + Reb + Ast", 19.5, 105, None, "Novig", "RotoBaller", POELTL_PRA],
    ["Matas Buzelis", "Bulls", P_BKN_CHI, "Puntos", 19.5, 105, None, "Fanatics", "RotoBaller", BUZELIS_PTS],
]


# ---------- NFL: props de jugadores ----------
# Mismo formato. Valores: todos los partidos que jugo en 2026 (NFL.com game logs), del mas viejo al mas nuevo.
# Lunes 7 dic: sin props NFL con momio de los dos lados y game logs verificados en esta edicion
PROPS_NFL = [
]

# ---------- Minutos y proyeccion (props) ----------
# MINUTOS: minutos de cada uno de sus ultimos partidos, en el mismo orden que sus valores.
# PROYECCION: ajustes verificados para hoy: {"Jugador": {"min": 37, "factor": 1.05, "texto": "..."}}
MINUTOS = {
    "Pascal Siakam": SIAKAM_MIN, "Brandon Miller": MILLER_MIN, "Jakob Poeltl": POELTL_MIN, "Matas Buzelis": BUZELIS_MIN,
}
PROYECCION = {
}


# ---------- Draftea (o cualquier casa con lineas alternas) ----------
#   [jugador, mercado, lado, linea, momio]   ej. ["Jalen Brunson", "Puntos", "Over", 22.5, -250]
DRAFTEA = [
]


# ---------- NFL: Monday Night Football (semana 13) y lineas de la semana 14 ----------
# Equipo: (partidos jugados, puntos a favor, puntos en contra)
# Tabla de ESPN UK (antes del domingo 6 dic) + marcadores finales del domingo (CBS, ESPN y NFL.com).
NFL_EQUIPOS = {
    "BUF": ("Bills", 12, 350, 244), "MIA": ("Dolphins", 12, 179, 314), "NE": ("Patriots", 12, 282, 276),
    "NYJ": ("Jets", 12, 244, 290), "CLE": ("Browns", 12, 228, 246), "PIT": ("Steelers", 12, 254, 216),
    "BAL": ("Ravens", 12, 265, 320), "CIN": ("Bengals", 12, 327, 251), "TEN": ("Titans", 12, 244, 347),
    "IND": ("Colts", 12, 241, 331), "HOU": ("Texans", 12, 295, 258), "JAX": ("Jaguars", 12, 333, 214),
    "LAC": ("Chargers", 12, 190, 321), "DEN": ("Broncos", 12, 282, 247), "KC": ("Chiefs", 12, 298, 186),
    "LV": ("Raiders", 12, 291, 340), "PHI": ("Eagles", 12, 244, 314), "WSH": ("Commanders", 12, 265, 287),
    "NYG": ("Giants", 12, 283, 277), "DAL": ("Cowboys", 12, 375, 351), "MIN": ("Vikings", 12, 244, 192),
    "GB": ("Packers", 12, 272, 267), "CHI": ("Bears", 12, 328, 241), "DET": ("Lions", 12, 343, 271),
    "ATL": ("Falcons", 12, 227, 306), "NO": ("Saints", 12, 244, 309), "TB": ("Buccaneers", 12, 263, 259),
    "CAR": ("Panthers", 12, 309, 319), "ARI": ("Cardinals", 13, 247, 388), "SEA": ("Seahawks", 11, 240, 195),
    "LAR": ("Rams", 12, 284, 217), "SF": ("49ers", 12, 369, 246),
}

# visitante, local, spread del local, momio visitante, momio local, total, over, under, hora UTC, neutral, casa
# MNF: consenso de VegasInsider (3 dic). Semana 14: lineas de apertura de DraftKings (SI, 7 dic). SI solo trae el
# momio del favorito en el spread, asi que en la semana 14 el spread no entra (None) y solo se evaluan los totales.
CASA_NFL = "Consenso VegasInsider"
DK = "DraftKings"
NFL_PARTIDOS = [
    ("DAL", "SEA", -7, -112, -107, 51.5, -112, -107, "2026-12-08T01:15:00Z", False, CASA_NFL),
    ("MIN", "NE", 5.5, None, None, 39.5, -109, -110, "2026-12-11T01:15:00Z", False, DK),
    ("ATL", "CLE", -3.5, None, None, 37.5, -104, -115, "2026-12-13T18:00:00Z", False, DK),
    ("CHI", "MIA", 16.5, None, None, 42.5, -110, -110, "2026-12-13T18:00:00Z", False, DK),
    ("HOU", "WSH", 3.5, None, None, 43.5, -110, -110, "2026-12-13T18:00:00Z", False, DK),
    ("IND", "PHI", -4.5, None, None, 42.5, -115, -104, "2026-12-13T18:00:00Z", False, DK),
    ("NO", "CAR", -6.5, None, None, 45.5, -110, -110, "2026-12-13T18:00:00Z", False, DK),
    ("TB", "BAL", -1.5, None, None, 44.5, -110, -110, "2026-12-13T18:00:00Z", False, DK),
    ("TEN", "DET", -9.5, None, None, 54.5, -115, -104, "2026-12-13T18:00:00Z", False, DK),
    ("KC", "CIN", 1.5, None, None, 46.5, -110, -110, "2026-12-13T18:00:00Z", False, DK),
    ("DEN", "NYJ", 3.5, None, None, 41.5, -110, -110, "2026-12-13T18:00:00Z", False, DK),
    ("LAC", "LV", -3.5, None, None, 42.5, -110, -110, "2026-12-13T21:05:00Z", False, DK),
    ("NYG", "SEA", -7, None, None, 41.5, -114, -105, "2026-12-13T21:25:00Z", False, DK),
    ("LAR", "SF", -3.5, None, None, 47.5, -110, -110, "2026-12-13T21:25:00Z", False, DK),
    ("BUF", "GB", 2.5, None, None, 49.5, -110, -110, "2026-12-14T01:20:00Z", False, DK),
    ("PIT", "JAX", -6.5, None, None, 41.5, -110, -110, "2026-12-15T01:15:00Z", False, DK),
]


# ---------- NHL de hoy: totales ----------
# (partidos, goles a favor, goles en contra)  Fox Sports (6 dic) + marcadores finales del domingo 6 dic (cbnc)
NHL_EQUIPOS = {
    "BOS": ("Bruins", 28, 99, 80), "BUF": ("Sabres", 30, 96, 102), "DET": ("Red Wings", 29, 73, 88),
    "FLA": ("Panthers", 30, 95, 86), "MTL": ("Canadiens", 31, 86, 92), "OTT": ("Senators", 32, 102, 89),
    "TB": ("Lightning", 28, 91, 83), "TOR": ("Maple Leafs", 31, 94, 104), "CAR": ("Hurricanes", 29, 117, 64),
    "CBJ": ("Blue Jackets", 27, 68, 82), "NJ": ("Devils", 30, 118, 88), "NYI": ("Islanders", 29, 87, 84),
    "NYR": ("Rangers", 29, 85, 82), "PHI": ("Flyers", 32, 81, 107), "PIT": ("Penguins", 30, 92, 108),
    "WSH": ("Capitals", 27, 100, 97), "CHI": ("Blackhawks", 31, 77, 115), "COL": ("Avalanche", 29, 120, 80),
    "DAL": ("Stars", 29, 88, 76), "MIN": ("Wild", 32, 115, 77), "NSH": ("Predators", 30, 95, 88),
    "STL": ("Blues", 30, 100, 94), "UTA": ("Mammoth", 32, 105, 115), "WPG": ("Jets", 32, 99, 105),
    "ANA": ("Ducks", 31, 118, 117), "CGY": ("Flames", 31, 76, 110), "EDM": ("Oilers", 32, 120, 94),
    "LA": ("Kings", 27, 81, 87), "SJ": ("Sharks", 33, 88, 128), "SEA": ("Kraken", 28, 92, 98),
    "VAN": ("Canucks", 32, 86, 142), "VGK": ("Golden Knights", 31, 109, 91),
}

# visitante, local, linea, over, under, hora UTC
# Lunes 7 dic: totales de DraftKings (pagina de momios de ESPN). Ningun equipo viene de jugar el domingo.
CASA_NHL = "DraftKings"
NHL_PARTIDOS = [
    ("COL", "NYI", 6.5, 105, -125, "2026-12-07T18:00:00Z"),
    ("CBJ", "TB", 5.5, -135, 114, "2026-12-08T00:00:00Z"),
    ("NJ", "NYR", 6.5, 105, -125, "2026-12-08T00:00:00Z"),
    ("WSH", "VAN", 6.5, -122, 102, "2026-12-08T02:00:00Z"),
]


# ---------- Futbol: totales ----------
# Formato: (partidos, goles a favor, goles en contra); partidos: (local, visitante, linea, over, under, hora UTC, casa)
# Champions League, jornada 6 (8 y 9 dic). Tabla de la fase de liga despues de la jornada 5 (fcbayern.com, igual a
# los 90 resultados de UEFA). Momios: The Football Faithful (mejor precio UK), Forza Football (BetMGM, Netwin, Bethard).
# Fuera: Villarreal-Sabah y Bayern-Slavia (precio repetido en varias paginas, parece error del feed) y los partidos
# que solo tenian momios de Kickoff capturados el 26 nov (Slovan-Shakhtar, LASK-Fenerbahce, Lens-Bodo, PSV-Atletico,
# Stuttgart-Lille). LaLiga y Serie A del lunes no entran: sus momios eran del 23-24 nov.
EPL_EQUIPOS = {}
EPL_PARTIDOS = []
LALIGA_EQUIPOS = {}
LALIGA_PARTIDOS = []
BUNDES_EQUIPOS = {}
BUNDES_PARTIDOS = []
UCL_EQUIPOS = {
    "Real Madrid": (5, 18, 8), "PSG": (5, 22, 7), "Como": (5, 20, 6), "Barcelona": (5, 18, 7), "Liverpool": (5, 17, 10),
    "Real Betis": (5, 10, 6), "Arsenal": (5, 9, 4), "Man City": (5, 14, 9), "Sporting CP": (5, 10, 6), "Dortmund": (5, 8, 6),
    "Aston Villa": (5, 12, 7), "Inter": (5, 10, 6), "Club Brugge": (5, 11, 10), "Galatasaray": (5, 9, 9), "Bayern": (5, 13, 7),
    "Fenerbahce": (5, 7, 11), "Stuttgart": (5, 7, 6), "Atletico Madrid": (5, 6, 5), "Man United": (5, 10, 10),
    "Bodo/Glimt": (5, 5, 9), "LASK": (5, 10, 10), "Porto": (5, 7, 7), "RB Leipzig": (5, 8, 12), "Villarreal": (5, 9, 14),
    "Roma": (5, 12, 10), "Shakhtar": (5, 4, 5), "Viking": (5, 9, 12), "Napoli": (5, 8, 13), "Lille": (5, 6, 11),
    "PSV": (5, 4, 9), "AEK Atenas": (5, 5, 12), "Feyenoord": (5, 4, 12), "Sabah": (5, 5, 14), "Lens": (5, 5, 19),
    "Slavia Praga": (5, 5, 10), "Slovan Bratislava": (5, 1, 19),
}
UCL_PARTIDOS = [
    ("Viking", "Feyenoord", 2.5, -278, 225, "2026-12-08T17:45:00Z", "Ladbrokes / William Hill"),
    ("AEK Atenas", "Galatasaray", 2.5, -200, 150, "2026-12-08T20:00:00Z", "William Hill"),
    ("Roma", "Sporting CP", 3.5, 108, -133, "2026-12-08T20:00:00Z", "Netwin"),
    ("Aston Villa", "PSG", 2.5, -250, 188, "2026-12-08T20:00:00Z", "BetMGM"),
    ("Barcelona", "Man City", 3.5, -175, 138, "2026-12-08T20:00:00Z", "BetMGM"),
    ("Man United", "RB Leipzig", 3.5, -125, 100, "2026-12-08T20:00:00Z", "BetMGM"),
    ("Napoli", "Club Brugge", 2.5, -250, 200, "2026-12-08T20:00:00Z", "Netwin"),
    ("Real Betis", "Como", 2.5, -189, 150, "2026-12-09T17:45:00Z", "Netwin"),
    ("Arsenal", "Real Madrid", 2.5, -192, 155, "2026-12-09T20:00:00Z", "Bethard"),
    ("Dortmund", "Inter", 2.5, -233, 185, "2026-12-09T20:00:00Z", "Netwin"),
    ("Liverpool", "Porto", 2.5, -200, 163, "2026-12-09T20:00:00Z", "BetMGM"),
]


# ---------- Ultimo enfrentamiento ----------
# marcador: [[visitante, puntos], [local, puntos]]  -  solo datos verificados con 2 fuentes.
BR = "https://www.basketball-reference.com/boxscores/"
CBS = "https://www.cbssports.com/nfl/gametracker/boxscore/"
ULTIMO_DUELO = {
    "nfl_DAL_SEA": {"fecha": "2023-11-30", "liga": "NFL 2023", "marcador": [["Seahawks", 35], ["Cowboys", 41]],
                    "detalle": "En Dallas", "fuente": "https://www.pro-football-reference.com/boxscores/202311300dal.htm"},
    "nhl_WSH_VAN": {"fecha": "2026-12-01", "liga": "NHL 2026-27", "marcador": [["Capitals", 3], ["Canucks", 0]],
                    "detalle": "Blanqueada de Logan Thompson",
                    "fuente": "https://thehockeynews.com/nhl/vancouver-canucks/game-day/canucks-suffer-first-shutout-of-the-season-in-3-0-loss-to-the-capitals"},
    "nhl_CBJ_TB": {"fecha": "2026-11-12", "liga": "NHL 2026-27", "marcador": [["Lightning", 3], ["Blue Jackets", 1]],
                   "detalle": "En Columbus", "fuente": "https://www.nhl.com/news/tampa-bay-lightning-columbus-blue-jackets-game-recap-november-12-2026"},
    "nhl_NJ_NYR": {"fecha": "2026-10-15", "liga": "NHL 2026-27", "marcador": [["Devils", 7], ["Rangers", 1]],
                   "fuente": "https://www.nhl.com/devils/game-day/njd-vs-nyr/10-15-2026/2026020113/game-story-2026020113"},
}

# Ultimo partido de cada jugador contra el rival de hoy: pts, reb, ast, tri (triples metidos), min (minutos)
ULTIMO_DUELO_JUGADOR = {
    "Pascal Siakam": {"fecha": "2026-10-30", "equipo": "Pacers", "rival": "Heat", "pts": 13, "reb": 5, "ast": 4, "tri": 0, "min": 29,
                      "fuente": "https://www.cbssports.com/nba/gametracker/recap/NBA_20261030_IND@MIA/"},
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
    "Premier League": (EPL_EQUIPOS, EPL_PARTIDOS, "epl", "soccer_epl", "DraftKings"),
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


NOTA = ("Edicion del " + EDICION + " (a mano, sin la API): Monday Night Football Cowboys @ Seahawks (consenso de "
        "VegasInsider), totales de la semana 14 de la NFL (apertura de DraftKings; el spread no entra porque solo se publico "
        "el momio del favorito), 4 props NBA de hoy (solo el Over tenia momio), 4 totales NHL de hoy (DraftKings) y 11 partidos "
        "de la jornada 6 de la Champions (8 y 9 dic). La tabla NFL suma los marcadores del domingo a la tabla de ESPN. "
        "Varios momios son de dias anteriores: revisa tu casa antes de apostar. "
        "Solo se publica con 55% o mas, 3% o mas de ventaja y nivel A o B.")

FUENTES = [
    ["VegasInsider - Cowboys @ Seahawks", "https://www.vegasinsider.com/nfl/cowboys-vs-seahawks-prediction-odds-december-7-2026/"],
    ["Seahawks.com - reporte de lesiones semana 13", "https://www.seahawks.com/news/week-13-injury-report-seahawks-vs-cowboys"],
    ["SI - momios de apertura NFL semana 14 (DraftKings)", "https://www.si.com/betting/nfl-week-14-opening-odds-for-every-game-49ers-favored-vs-rams-bengals-favored-vs-chiefs-bills-favored-on-snf-2026"],
    ["ESPN UK - tabla NFL", "https://www.espn.co.uk/nfl/table/_/group/league"],
    ["CBS Sports - marcadores NFL semana 13", "https://www.cbssports.com/nfl/scoreboard/"],
    ["NFL.com - semana 13", "https://www.nfl.com/news/2026-nfl-season-week-13-what-we-learned-from-sunday-s-games"],
    ["BettingPros - Siakam", "https://www.bettingpros.com/articles/nba-picks-predictions-monday-12-7-2026/"],
    ["Dimers - props NBA 7 dic", "https://www.dimers.com/nba/news/nba-player-props-12-07-2026-ac"],
    ["RotoBaller - props NBA 7 dic", "https://www.rotoballer.com/best-nba-player-prop-bets-for-today-12-7-26/2014778"],
    ["ESPN - game log Pascal Siakam", "https://africa.espn.com/nba/player/gamelog/_/id/3149673/pascal-siakam"],
    ["ESPN - game log Brandon Miller", "https://www.espn.com/nba/player/gamelog/_/id/4433287"],
    ["ESPN - game log Jakob Poeltl", "https://africa.espn.com/nba/player/gamelog/_/id/3134908/jakob-poeltl"],
    ["ESPN - game log Matas Buzelis", "https://www.espn.com/nba/player/gamelog/_/id/4711294"],
    ["ESPN - momios NHL (DraftKings)", "https://www.espn.com/nhl/odds"],
    ["Fox Sports - tabla NHL", "https://www.foxsports.com/nhl/standings?type=division"],
    ["cbnc - resultados NHL del domingo", "https://cbnc.com/monday-morning-nhl-recap-december-7-2026/"],
    ["FC Bayern - tabla Champions", "https://fcbayern.com/en/matches/profis/champions-league/2026-2027/fc-bayern-muenchen-sk-slavia-prag-08-12-2026/standings"],
    ["UEFA - calendario fase de liga", "https://www.uefa.com/uefachampionsleague/news/02a8-2174c9e9019d-f909a77bd77a-1000--2026-27-champions-league-all-the-league-phase-fixtures-a/"],
    ["The Football Faithful - Viking vs Feyenoord", "https://thefootballfaithful.com/viking-vs-feyenoord-prediction-odds-08-12-2026/"],
    ["The Football Faithful - AEK vs Galatasaray", "https://thefootballfaithful.com/aek-athens-vs-galatasaray-prediction-odds-08-12-2026/"],
    ["Forza - Roma vs Sporting", "https://forzafootball.com/it/gioca/pronostici/roma-vs-sporting-pronostico-quote-champions-league-6-giornata"],
    ["Forza - Aston Villa vs PSG", "https://forzafootball.com/gb/play/betting-tips/aston-villa-vs-psg-champions-league-predictions-odds"],
    ["Forza - Barcelona vs Man City", "https://forzafootball.com/gb/play/betting-tips/barcelona-vs-manchester-city-champions-league-predictions-odds"],
    ["Forza - Man United vs Leipzig", "https://forzafootball.com/gb/play/betting-tips/manchester-united-vs-rb-leipzig-champions-league-predictions-odds"],
    ["Forza - Napoli vs Brugge", "https://forzafootball.com/it/gioca/pronostici/napoli-vs-club-brugge-pronostico-quote-champions-league-6-giornata"],
    ["Forza - Betis vs Como", "https://forzafootball.com/it/gioca/pronostici/betis-vs-como-pronostico-quote-champions-league-6-giornata"],
    ["Forza - Arsenal vs Real Madrid", "https://forzafootball.com/sv/spela/speltips/arsenal-vs-real-madrid-champions-league-speltips-odds"],
    ["Forza - Dortmund vs Inter", "https://forzafootball.com/it/gioca/pronostici/dortmund-vs-inter-pronostico-quote-champions-league-6-giornata"],
    ["Forza - Liverpool vs Porto", "https://forzafootball.com/gb/play/betting-tips/liverpool-vs-porto-champions-league-predictions-odds"],
]

if __name__ == "__main__":
    main()
