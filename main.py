"""main.py — Interface du jeu « Policiers et voleur » (les deux bots jouent seuls)."""
import math
import threading
import tkinter as tk

import police_bot
import thief_bot
from board import (ARC_CENTER, ARC_RADIUS, DIRS, INITIAL_STATE, NODES, POLICE, R_BIG,
                   R_SMALL, THIEF, apply_move, winner)

SIZE, SCALE = 640, 28
LINE = "#2b4c7e"
DELAY_MS = 700


def px(x, y):
    return SIZE / 2 + x * SCALE, SIZE / 2 - y * SCALE


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Policiers et voleur")
        self.resizable(False, False)
        self.canvas = tk.Canvas(self, width=SIZE, height=SIZE, bg="white", highlightthickness=0)
        self.canvas.pack()
        self.status = tk.Label(self, font=("", 13, "bold"))
        self.status.pack(pady=4)
        tk.Button(self, text="Nouvelle partie", command=self.new_game).pack(pady=(0, 10))
        self.game_id = 0
        # Chaque bot prépare son minimax en arrière-plan : la fenêtre s'ouvre tout de suite.
        self.ready = {THIEF: threading.Event(), POLICE: threading.Event()}
        threading.Thread(target=self.prepare_bots, daemon=True).start()
        self.new_game()

    def prepare_bots(self):
        thief_bot.prepare(INITIAL_STATE)
        self.ready[THIEF].set()
        police_bot.prepare(INITIAL_STATE)
        self.ready[POLICE].set()

    def new_game(self):
        self.game_id += 1
        self.state, self.moves, self.last = INITIAL_STATE, 0, None
        self.draw()
        gid = self.game_id
        self.after(DELAY_MS, lambda: self.step(gid))

    def step(self, gid):
        if gid != self.game_id or winner(self.state):
            return
        if not self.ready[self.state.turn].is_set():          # bot pas encore prêt
            self.after(50, lambda: self.step(gid))
            return
        bot = thief_bot if self.state.turn == THIEF else police_bot
        who, to = bot.choose_move(self.state)
        frm = self.state.thief if who == -1 else self.state.cops[who]
        self.last = (frm, to)
        self.state = apply_move(self.state, (who, to))
        self.moves += 1
        self.draw()
        self.after(DELAY_MS, lambda: self.step(gid))

    def draw(self):
        c = self.canvas
        c.delete("all")
        for r in (R_BIG, R_SMALL):
            c.create_oval(*px(-r, r), *px(r, -r), outline=LINE, width=4)
        c.create_line(*px(-R_BIG, 0), *px(R_BIG, 0), fill=LINE, width=4)
        c.create_line(*px(0, -R_BIG), *px(0, R_BIG), fill=LINE, width=4)
        half = math.asin(5 / ARC_RADIUS)
        for a in DIRS.values():
            ar = math.radians(a)
            cx, cy = ARC_CENTER * math.cos(ar), ARC_CENTER * math.sin(ar)
            pts = []
            for k in range(41):
                t = ar + math.pi - half + 2 * half * k / 40
                pts += px(cx + ARC_RADIUS * math.cos(t), cy + ARC_RADIUS * math.sin(t))
            c.create_line(*pts, fill=LINE, width=4, smooth=True)
        if self.last:
            c.create_line(*px(*NODES[self.last[0]]), *px(*NODES[self.last[1]]),
                          fill="#999", width=3, dash=(6, 4), arrow="last")
        for x, y in NODES.values():
            X, Y = px(x, y)
            c.create_oval(X - 8, Y - 8, X + 8, Y + 8, fill="white", outline=LINE, width=2)
        self.piece(self.state.thief, "#e8a317", "V")
        for i, n in enumerate(self.state.cops):
            self.piece(n, "#c0392b", f"P{i + 1}")

        w = winner(self.state)
        if w == THIEF:
            text = "Le voleur gagne !"
        elif w:
            text = f"Les policiers gagnent en {self.moves} demi-coups !"
        else:
            text = "Tour : " + ("voleur" if self.state.turn == THIEF else "policiers")
        self.status.config(text=text)

    def piece(self, node, color, label):
        X, Y = px(*NODES[node])
        self.canvas.create_oval(X - 17, Y - 17, X + 17, Y + 17, fill=color, outline="black", width=2)
        self.canvas.create_text(X, Y, text=label, fill="white", font=("", 12, "bold"))


if __name__ == "__main__":
    App().mainloop()
