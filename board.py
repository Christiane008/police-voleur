"""
board.py — Terrain et règles de « Policiers et voleur ».

Nœuds (21 intersections) :
    C            centre
    iN iE iS iO  petit cercle ∩ croix
    aN aE aS aO  milieu de chaque arc
    pN pE pS pO  pointes de la croix
    bNE bNO ...  extrémités des arcs (bNE = arc Nord, côté Est)
"""
import math
from dataclasses import dataclass

# ---------------------------------------------------------------- géométrie
DIRS = {"N": 90, "E": 0, "S": -90, "O": 180}
R_BIG = 10.0
R_SMALL = 2.5
ARC_CENTER = 12.0
ARC_RADIUS = math.hypot(5.0, ARC_CENTER - R_BIG * math.sin(math.radians(60)))


def _pt(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


NODES = {"C": (0.0, 0.0)}
_ring = {}                                  # nœuds du grand cercle -> angle
for d, a in DIRS.items():
    NODES["i" + d] = _pt(R_SMALL, a)
    NODES["a" + d] = _pt(ARC_CENTER - ARC_RADIUS, a)
    NODES["p" + d] = _pt(R_BIG, a)
    _ring["p" + d] = a % 360
    for s in (30, -30):
        side = min((x for x in DIRS if x != d),
                   key=lambda x: abs((a + s - DIRS[x] + 180) % 360 - 180))
        NODES[f"b{d}{side}"] = _pt(R_BIG, a + s)
        _ring[f"b{d}{side}"] = (a + s) % 360

# -------------------------------------------------------------------- graphe
ADJ = {n: set() for n in NODES}


def _link(u, v):
    ADJ[u].add(v)
    ADJ[v].add(u)


for d in DIRS:
    _link("C", "i" + d)
    _link("i" + d, "a" + d)
    _link("a" + d, "p" + d)
for n in NODES:
    if n.startswith("b"):
        _link("a" + n[1], n)
for u, v in (("iN", "iE"), ("iE", "iS"), ("iS", "iO"), ("iO", "iN")):
    _link(u, v)
_order = sorted(_ring, key=_ring.get)
for k in range(len(_order)):
    _link(_order[k], _order[(k + 1) % len(_order)])

# -------------------------------------------------------------------- règles
THIEF, POLICE = "V", "P"


@dataclass(frozen=True)
class State:
    thief: str
    cops: tuple          # (P1, P2, P3)
    turn: str            # "V" ou "P"


INITIAL_STATE = State("C", ("iE", "pN", "pS"), THIEF)

# Un coup = (qui, destination) ; qui = -1 pour le voleur, 0/1/2 pour P1/P2/P3


def legal_moves(state):
    if state.turn == THIEF:
        return [(-1, n) for n in ADJ[state.thief] if n not in state.cops]
    occupied = set(state.cops) | {state.thief}
    return [(i, n) for i, c in enumerate(state.cops) for n in ADJ[c] if n not in occupied]


def apply_move(state, move):
    who, to = move
    if who == -1:
        return State(to, state.cops, POLICE)
    cops = list(state.cops)
    cops[who] = to
    return State(state.thief, tuple(cops), THIEF)


def winner(state):
    """'V' si le voleur est revenu au centre, 'P' s'il est coincé, sinon None."""
    if state.thief == "C" and state.turn == POLICE:
        return THIEF
    if state.turn == THIEF and not legal_moves(state):
        return POLICE
    return None
