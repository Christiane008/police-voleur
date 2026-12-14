"""
thief_bot.py — Bot du VOLEUR, algorithme MINIMAX.

Score vu par le voleur :
    +1000  le voleur est au centre (victoire)
    -1000  le voleur est coincé (défaite)
        0  inconnu à cette profondeur
Chaque demi-coup rapproche le score de 0 d'un point : gagner vite vaut plus,
perdre tard vaut mieux.

Le voleur MAXIMISE, les policiers MINIMISENT.
La plus longue partie possible (jeu parfait) dure 39 demi-coups :
avec une profondeur de 40, le minimax voit toujours la fin → jeu parfait.
"""
import random

from board import ADJ, NODES, THIEF, apply_move, legal_moves

DEPTH = 40

# Cases numérotées et voisins précalculés (calcul rapide)
_ID = {n: i for i, n in enumerate(sorted(NODES))}
_CENTER = _ID["C"]
_NEIGHBORS = [tuple(_ID[v] for v in ADJ[n]) for n in sorted(NODES)]

_solved = {}        # position -> score exact
_open = {}          # position -> profondeur maximale explorée sans conclusion


def minimax(thief, cops, thief_turn, depth):
    """thief : case du voleur ; cops : cases des policiers (triées) ;
    thief_turn : True si c'est au voleur de jouer."""
    if thief_turn:
        moves = [v for v in _NEIGHBORS[thief] if v not in cops]
        if not moves:
            return -1000                        # coincé
    elif thief == _CENTER:
        return 1000                             # revenu au centre
    if depth == 0:
        return 0

    key = (thief, cops, thief_turn)
    if key in _solved:
        v = _solved[key]
        return v if 1000 - abs(v) <= depth else 0
    if _open.get(key, -1) >= depth:
        return 0

    if thief_turn:                              # MAX : le voleur
        best = -2000
        for v in moves:
            best = max(best, minimax(v, cops, False, depth - 1))
            if best == 1000:
                break
    else:                                       # MIN : les policiers
        best = 2000
        for i, p in enumerate(cops):
            others = cops[:i] + cops[i + 1:]
            for v in _NEIGHBORS[p]:
                if v != thief and v not in cops:
                    best = min(best, minimax(thief, tuple(sorted(others + (v,))), True, depth - 1))
            if best == -1000:
                break

    if best == 0:
        _open[key] = depth
        return 0
    best = best - 1 if best > 0 else best + 1
    _solved[key] = best
    return best


def _score(state):
    cops = tuple(sorted(_ID[c] for c in state.cops))
    return minimax(_ID[state.thief], cops, state.turn == THIEF, DEPTH - 1)


def prepare(state):
    """Calcule le minimax depuis `state` (les coups suivants seront instantanés)."""
    for m in legal_moves(state):
        _score(apply_move(state, m))


def choose_move(state):
    moves = legal_moves(state)
    scores = [_score(apply_move(state, m)) for m in moves]
    best = max(scores)
    return random.choice([m for m, s in zip(moves, scores) if s == best])
