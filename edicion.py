# ============================================
# EDICION DE PICKLAB
# Edicion: jueves 24 de diciembre de 2026 (NFL semana 16 completa y Premier League del 26-27 dic)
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

EDICION = "jueves 24 de diciembre"
FECHA_EDICION = "2026-12-24"  # para el historial (AAAA-MM-DD)

sin_comision = motor.sin_comision


def texto_linea(punto):
    if punto == int(punto):
        return str(int(punto))
    return str(punto)

# ---------- NBA: props de esta noche ----------

# Jueves 24 dic: sin NBA hoy. Para Navidad (5 partidos) no se encontraron props de 2026 con linea y momio
# (SI y NBA.com eran de anos pasados; Legion Report y BetMGM no abrieron).
PROPS_NBA = [
]


# ---------- NFL: props de jugadores ----------
# Mismo formato. Valores: todos los partidos que jugo en 2026 (NFL.com game logs), del mas viejo al mas nuevo.
# Jueves 24 dic: sin props NFL con momio de los dos lados y game logs verificados en esta edicion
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


# ---------- NFL: semana 16 (jueves 24 a lunes 28 dic) ----------
# Equipo: (partidos jugados, puntos a favor, puntos en contra)
# Tabla despues de la semana 15 (CBS Sports) + MNF del lunes 21: Patriots 23 - 20 Chiefs (FOX Sports/AP y theScore).
NFL_EQUIPOS = {
    "BUF": ("Bills", 14, 424, 309), "NE": ("Patriots", 14, 314, 306), "NYJ": ("Jets", 14, 301, 328),
    "MIA": ("Dolphins", 14, 209, 371), "CIN": ("Bengals", 14, 377, 316), "PIT": ("Steelers", 14, 276, 256),
    "CLE": ("Browns", 14, 268, 280), "BAL": ("Ravens", 14, 310, 366), "JAX": ("Jaguars", 14, 376, 233),
    "HOU": ("Texans", 14, 324, 296), "IND": ("Colts", 14, 282, 351), "TEN": ("Titans", 14, 288, 392),
    "DEN": ("Broncos", 14, 337, 299), "KC": ("Chiefs", 14, 338, 239), "LV": ("Raiders", 14, 339, 412),
    "LAC": ("Chargers", 14, 252, 370), "NYG": ("Giants", 14, 314, 328), "WSH": ("Commanders", 14, 308, 328),
    "DAL": ("Cowboys", 14, 408, 417), "PHI": ("Eagles", 14, 261, 366), "CHI": ("Bears", 14, 385, 298),
    "DET": ("Lions", 14, 401, 319), "MIN": ("Vikings", 14, 278, 228), "GB": ("Packers", 14, 337, 314),
    "CAR": ("Panthers", 14, 406, 374), "TB": ("Buccaneers", 14, 316, 323), "NO": ("Saints", 14, 311, 381),
    "ATL": ("Falcons", 14, 262, 354), "SF": ("49ers", 14, 427, 279), "SEA": ("Seahawks", 14, 339, 232),
    "LAR": ("Rams", 14, 326, 267), "ARI": ("Cardinals", 14, 261, 423),
}

# visitante, local, spread del local, momio visitante, momio local, total, over, under, hora UTC, neutral, casa
# Spread y total con momio de los dos lados: tabla de VegasInsider (actualizada 23 dic, 4:56 pm ET).
# Las lineas se compararon con FOX Sports (bet365, 23 dic): coinciden o difieren medio punto.
CASA_NFL = "VegasInsider (consenso)"
NFL_PARTIDOS = [
    ("HOU", "PHI", 7, -107, -112, 35.5, -112, -107, "2026-12-25T01:15:00Z", False),
    ("GB", "CHI", -3.5, -119, -101, 48.5, -104, -115, "2026-12-25T18:00:00Z", False),
    ("BUF", "DEN", 3, -112, -107, 52.5, -108, -111, "2026-12-25T21:30:00Z", False),
    ("LAR", "SEA", -3.5, -109, -110, 40.5, -103, -116, "2026-12-26T01:15:00Z", False),
    ("CIN", "IND", 7.5, -106, -113, 53.5, -119, -101, "2026-12-26T21:30:00Z", False),
    ("WSH", "MIN", -7, -107, -112, 42.5, -113, -107, "2026-12-27T01:00:00Z", False),
    ("ARI", "NO", -6.5, -112, -107, 44.5, -110, -110, "2026-12-27T18:00:00Z", False),
    ("NE", "NYJ", -2.5, -107, -112, 41.5, -103, -117, "2026-12-27T18:00:00Z", False),
    ("CLE", "BAL", -3, -109, -110, 41.5, -103, -116, "2026-12-27T18:00:00Z", False),
    ("LAC", "MIA", 4.5, -105, -114, 41.5, -105, -114, "2026-12-27T18:00:00Z", False),
    ("TB", "ATL", 3, -102, -118, 42.5, -115, -104, "2026-12-27T18:00:00Z", False),
    ("CAR", "PIT", 3, -105, -114, 42.5, -119, -101, "2026-12-27T18:00:00Z", False),
    ("TEN", "LV", -3, -112, -107, 51.5, -118, -102, "2026-12-27T21:05:00Z", False),
    ("SF", "KC", 3, -117, -102, 47.5, -101, -119, "2026-12-27T21:25:00Z", False),
    ("JAX", "DAL", 3.5, -114, -105, 54.5, -116, -104, "2026-12-28T01:20:00Z", False),
    ("NYG", "DET", -6, -112, -107, 50.5, -104, -116, "2026-12-29T01:15:00Z", False),
]


# ---------- NHL de hoy: totales ----------
# (partidos, goles a favor, goles en contra)  Hockey-Reference (copia del 20 dic; partidos hasta el 19 dic).
# Champs or Chumps (hasta el 19 dic) coincide en partidos jugados y record de los 32 equipos.
NHL_EQUIPOS = {
    "OTT": ("Senators", 37, 117, 102), "FLA": ("Panthers", 36, 119, 102), "TB": ("Lightning", 35, 113, 105),
    "MTL": ("Canadiens", 37, 108, 111), "BOS": ("Bruins", 35, 120, 110), "BUF": ("Sabres", 35, 112, 116),
    "TOR": ("Maple Leafs", 37, 105, 124), "DET": ("Red Wings", 35, 91, 111), "CAR": ("Hurricanes", 35, 142, 73),
    "NJ": ("Devils", 36, 148, 100), "NYR": ("Rangers", 36, 100, 113), "NYI": ("Islanders", 35, 101, 101),
    "WSH": ("Capitals", 33, 118, 112), "PHI": ("Flyers", 37, 101, 118), "PIT": ("Penguins", 36, 112, 123),
    "CBJ": ("Blue Jackets", 34, 93, 111), "MIN": ("Wild", 38, 132, 98), "COL": ("Avalanche", 35, 134, 98),
    "DAL": ("Stars", 34, 103, 92), "UTA": ("Mammoth", 38, 123, 125), "NSH": ("Predators", 35, 115, 106),
    "WPG": ("Jets", 37, 115, 116), "STL": ("Blues", 37, 123, 121), "CHI": ("Blackhawks", 35, 88, 133),
    "EDM": ("Oilers", 38, 138, 103), "VGK": ("Golden Knights", 36, 124, 110), "ANA": ("Ducks", 37, 135, 137),
    "SJ": ("Sharks", 39, 112, 146), "SEA": ("Kraken", 34, 116, 123), "CGY": ("Flames", 37, 92, 133),
    "LA": ("Kings", 33, 99, 109), "VAN": ("Canucks", 38, 97, 164),
}

# visitante, local, linea, over, under, hora UTC, casa
# Jueves 24 a sabado 26 dic: la NHL esta en su pausa de Navidad. Los partidos del 27 y 28 dic todavia no tenian
# momios de over/under publicados al armar esta edicion: sin NHL.
CASA_NHL = "Casa no indicada"
NHL_PARTIDOS = [
]


# ---------- Futbol: totales ----------
# Formato: (partidos, goles a favor, goles en contra); partidos: (local, visitante, linea, over, under, hora UTC, casa)
# Tabla despues de la jornada 16 (VAVEL y Football Web Pages, 21 dic; coinciden en los 20 equipos).
# Momios: BetRivers (RG.org, 24 dic) y bet365 (MightyTips, 24 dic), con Over y Under de la misma linea.
EPL_EQUIPOS = {
    "Arsenal": (16, 28, 14), "Man City": (16, 32, 21), "Brighton": (16, 32, 11), "Liverpool": (16, 23, 16),
    "Leeds": (16, 22, 12), "Brentford": (16, 29, 17), "Aston Villa": (16, 29, 23), "Newcastle": (16, 25, 21),
    "Hull City": (16, 22, 16), "Chelsea": (16, 30, 29), "Bournemouth": (16, 22, 22), "Tottenham": (16, 17, 17),
    "Nottm Forest": (16, 17, 21), "Everton": (16, 18, 23), "Coventry": (16, 17, 34), "Sunderland": (16, 14, 25),
    "Fulham": (16, 15, 23), "Crystal Palace": (16, 22, 38), "Ipswich": (16, 18, 35), "Man United": (16, 21, 35),
}
EPL_PARTIDOS = [
    ("Aston Villa", "Leeds", 2.5, -112, -114, "2026-12-26T12:30:00Z", "BetRivers"),
    ("Tottenham", "Bournemouth", 2.5, -139, 110, "2026-12-26T15:00:00Z", "bet365"),
    ("Newcastle", "Man City", 2.5, -189, 150, "2026-12-26T20:00:00Z", "bet365"),
    ("Coventry", "Chelsea", 3.5, 125, -161, "2026-12-27T14:00:00Z", "BetRivers"),
    ("Man United", "Nottm Forest", 2.5, -154, 120, "2026-12-27T16:30:00Z", "BetRivers"),
    ("Crystal Palace", "Arsenal", 2.5, -179, 140, "2026-12-27T19:00:00Z", "BetRivers"),
]
SERIEA_EQUIPOS = {
    "Lazio": (15, 34, 13), "Inter": (15, 43, 24), "AC Milan": (15, 31, 15), "Roma": (15, 41, 14), "Como": (15, 25, 13),
    "Frosinone": (15, 35, 26), "Juventus": (15, 24, 17), "Bologna": (15, 19, 17), "Atalanta": (15, 28, 27),
    "Napoli": (15, 20, 16), "Genoa": (15, 15, 25), "Cagliari": (15, 11, 21), "Torino": (15, 21, 25),
    "Monza": (15, 24, 30), "Lecce": (15, 14, 28), "Fiorentina": (15, 20, 31), "Sassuolo": (15, 18, 33),
    "Parma": (15, 11, 26), "Venezia": (15, 10, 26), "Udinese": (15, 16, 33),
}
SERIEA_PARTIDOS = [
]
LALIGA_EQUIPOS = {
    "Barcelona": (17, 68, 18), "Real Madrid": (17, 44, 14), "Atletico Madrid": (17, 37, 22), "Betis": (16, 28, 23),
    "Sevilla": (16, 28, 23), "Real Sociedad": (17, 28, 34), "Athletic Club": (16, 26, 17), "Villarreal": (16, 26, 20),
    "Alaves": (16, 25, 24), "Racing Santander": (16, 25, 36), "Deportivo": (16, 20, 24), "Osasuna": (16, 16, 29),
    "Espanyol": (16, 17, 17), "Rayo Vallecano": (16, 18, 30), "Valencia": (16, 15, 23), "Celta": (16, 14, 19),
    "Levante": (16, 22, 30), "Getafe": (16, 8, 26), "Elche": (16, 17, 26), "Malaga": (16, 13, 40),
}
LALIGA_PARTIDOS = [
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
    # Jueves 24 dic: no se verifico con 2 fuentes el ultimo enfrentamiento de los partidos de esta edicion.
}

# Ultimo partido de cada jugador contra el rival de hoy: pts, reb, ast, tri (triples metidos), min (minutos)
# Jueves 24 dic: sin props, no aplica.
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
    "nfl_HOU_PHI": [ajuste("Texans", 0.01, "Eagles con su tercer QB: Tanner McKee abre (Hurts fuera de la temporada, Joe Milton con esguince alto de tobillo) (VegasInsider, CBS Sports)"),
                    ajuste("Under", 0.01, "Eagles con QB de tercera linea: menos puntos esperados")],
    "nfl_CAR_PIT": [ajuste("Panthers", 0.01, "Steelers sin Mason Rudolph (isquiotibial): abre Will Howard (VegasInsider, FOX Sports)"),
                    ajuste("Under", 0.01, "Steelers con QB suplente: menos puntos esperados")],
    "epl_Newcastle_Man City": [ajuste("Under", 0.01, "Newcastle sin Yoane Wissa (suspendido), Livramento ni Jaouen (lesionados) (RG.org, MightyTips, Squawka)")],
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
    for fila in NHL_PARTIDOS:
        vis, loc, total, m_over, m_under, fecha = fila[:6]
        casa = fila[6] if len(fila) > 6 else CASA_NHL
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
        a = pick_equipo(*args, "Over " + texto_linea(total), m_over, p_over_m, p_over, min(gv, gl), expl, {"lado": "Over"}, casa)
        b = pick_equipo(*args, "Under " + texto_linea(total), m_under, p_under_m, 1 - p_over, min(gv, gl), expl, {"lado": "Under"}, casa)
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


NOTA = ("Edicion del " + EDICION + " (a mano, sin la API): los 16 partidos de la semana 16 de la NFL (jueves 24 a lunes 28 dic; "
        "spread y total con momio de los dos lados, consenso de VegasInsider del 23 dic) y 6 partidos de Premier League "
        "del 26 y 27 dic (BetRivers y bet365). Eagles con su tercer QB (Tanner McKee) y Steelers con Will Howard. "
        "No entraron: props NBA de Navidad (no se encontraron lineas 2026 con momio), NHL (pausa de Navidad; sin momios para el 27-28), "
        "Everton-Sunderland, Fulham-Brighton, Ipswich-Brentford y Hull-Liverpool (momios sin verificar), LaLiga, Bundesliga, "
        "Champions y Europa League (descanso), Serie A, Liga MX, UFC y tenis. "
        "Los momios cambian: revisa tu casa antes de apostar. "
        "Solo se publica con 55% o mas, 3% o mas de ventaja y nivel A o B.")

FUENTES = [
    ["VegasInsider - momios semana 16", "https://www.vegasinsider.com/nfl/nfl-week-16-odds-2026/"],
    ["FOX Sports - lineas semana 16 (bet365)", "https://www.foxsports.com/stories/nfl/2026-nfl-odds-week-16-lines-spreads-results-all-16-games"],
    ["FOX Sports - partidos de Navidad (DraftKings)", "https://amp.foxsports.com/stories/nfl/2026-nfl-christmas-odds-lines-spreads-what-know-all-4-games"],
    ["SportsbookReview - semana 16 (horarios)", "https://www.sportsbookreview.com/picks/nfl/week-16-odds-betting-lines-2026/"],
    ["CBS Sports - lineas semana 16", "https://www.cbssports.com/nfl/news/nfl-week-16-odds-betting-lines-for-every-game-2026/"],
    ["FOX Sports - Patriots 23-20 Chiefs", "https://www.foxsports.com/articles/nfl/patriots-beat-the-chiefs-2320-on-devitotohenry-td-pass-with-8-seconds-left-in-wild-comeback"],
    ["theScore - Patriots 23-20 Chiefs", "https://www.thescore.com/nfl/news/3690747/patriots-stun-chiefs-on-mnf-after-de-vito-leads-game-winning-drive"],
    ["CBS Sports - tabla NFL", "https://www.cbssports.com/nfl/standings/"],
    ["RG.org - Premier jornada 17 (BetRivers)", "https://rg.org/news/soccer/hull-vs-liverpool-newcastle-vs-man-city-premier-league-week-17-odds"],
    ["MightyTips - Newcastle vs Man City", "https://www.mightytips.com/football-predictions/newcastle-united-vs-manchester-city-prediction-26-12-2026/"],
    ["MightyTips - Tottenham vs Bournemouth", "https://www.mightytips.com/football-predictions/tottenham-vs-bournemouth-prediction-26-12-2026/"],
    ["Squawka - Newcastle vs Man City", "https://www.squawka.com/en/news/previews/newcastle-vs-manchester-city-predictions-betting-tips-26-12-26/"],
    ["SI - calendario Premier en Navidad", "https://www.si.com/soccer/full-premier-league-2026-27-christmas-schedule"],
    ["VAVEL - tabla Premier", "https://www.vavel.com/en/data/premier-league/standings/"],
    ["Football Web Pages - tabla Premier", "https://www.footballwebpages.co.uk/league-table/premier-league"],
]

if __name__ == "__main__":
    main()
