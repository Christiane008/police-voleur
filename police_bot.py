"""
police_bot.py — Bot des POLICIERS, algorithme MINIMAX.

Score vu par les policiers :
    +1000  le voleur est coincé (victoire)
    -1000  le voleur est revenu au centre (défaite)
        0  inconnu à cette profondeur
Chaque demi-coup rapproche le score de 0 d'un point.

Les policiers MAXIMISENT, le voleur MINIMISE.
Profondeur 40 > plus longue partie possible (39 demi-coups) → jeu parfait.
"""
import random

from board import ADJ, NODES, POLICE, apply_move, legal_moves

DEPTH = 40

_INDEX = {n: i for i, n in enumerate(sorted(NODES))}
_CENTER = _INDEX["C"]
_LINKS = [tuple(_INDEX[v] for v in ADJ[n]) for n in sorted(NODES)]

_known = {}         # position -> score définitif
_undecided = {}     # position -> profondeur explorée sans conclusion


def minimax(thief, cops, police_turn, depth):
    """thief : case du voleur ; cops : cases des policiers (triées, car les
    policiers sont interchangeables) ; police_turn : True si la police joue."""
    if police_turn:
        if thief == _CENTER:
            return -1000                        # le voleur s'est échappé
    else:
        escapes = [v for v in _LINKS[thief] if v not in cops]
        if not escapes:
            return 1000                         # voleur coincé
    if depth == 0:
        return 0

    pos = (thief, cops, police_turn)
    if pos in _known:
        s = _known[pos]
        return s if 1000 - abs(s) <= depth else 0
    if _undecided.get(pos, -1) >= depth:
        return 0

    if police_turn:                             # MAX : les policiers
        value = -2000
        for i, p in enumerate(cops):
            rest = cops[:i] + cops[i + 1:]
            for v in _LINKS[p]:
                if v == thief or v in cops:
                    continue
                value = max(value, minimax(thief, tuple(sorted(rest + (v,))), False, depth - 1))
            if value == 1000:
                break
    else:                                       # MIN : le voleur
        value = 2000
        for v in escapes:
            value = min(value, minimax(v, cops, True, depth - 1))
            if value == -1000:
                break

    if value == 0:
        _undecided[pos] = depth
        return 0
    value += -1 if value > 0 else 1
    _known[pos] = value
    return value


def _evaluate(state):
    cops = tuple(sorted(_INDEX[c] for c in state.cops))
    return minimax(_INDEX[state.thief], cops, state.turn == POLICE, DEPTH - 1)


def prepare(state):
    """Calcule le minimax depuis `state` (les coups suivants seront instantanés)."""
    for m in legal_moves(state):
        _evaluate(apply_move(state, m))


def choose_move(state):
    moves = legal_moves(state)
    scores = [_evaluate(apply_move(state, m)) for m in moves]
    top = max(scores)
    return random.choice([m for m, s in zip(moves, scores) if s == top])
