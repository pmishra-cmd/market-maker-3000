"""
app.py - Market Maker 3000: you versus Zen Bot.     python app.py

You run the only Space Coffee stand on the exchange. Set your spread, lean
your quotes when you hold too much, and try not to get flattened by insiders.
Zen Bot trades the same market with the same luck.
"""
import random
import tkinter as tk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import market as m
from theme import ASK, BID, CYAN, GRID, PANEL, SPACE, WHITE, YELLOW, legend, style

LINES = {"long": ["You own a lot of coffee. Lean down before the price does.", "That is not a position, that is a warehouse."],
         "short": ["You owe people coffee you do not have. Lean up.", "Very short. Very brave."],
         "news": ["NEWS! Someone knew before you did.", "An insider just visited. They were not here for the coffee."],
         "calm": ["Beep. Collecting spread.", "Inventory balanced. Robot heart at peace.", "Nice and boring. Boring pays."]}


class Game:
    def __init__(self, root):
        self.root = root
        root.title("Market Maker 3000")
        root.configure(bg=SPACE)
        tk.Label(root, text="★  MARKET MAKER 3000  ★", font=("Menlo", 22, "bold"), bg=SPACE, fg=CYAN).pack(pady=(12, 0))
        tk.Label(root, text="Today's product: Space Coffee. Buy low, sell high, stay awake.",
                 font=("Menlo", 12), bg=SPACE, fg=YELLOW).pack(pady=(0, 6))
        self.figure = Figure(figsize=(9.5, 4.8), facecolor=SPACE)
        self.canvas = FigureCanvasTkAgg(self.figure, root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10)
        self.board = tk.Label(root, bg=SPACE, fg=WHITE, font=("Menlo", 13))
        self.board.pack(pady=4)
        self.robot = tk.Label(root, bg=PANEL, fg=YELLOW, font=("Menlo", 13), pady=7)
        self.robot.pack(fill="x", padx=14)
        row = tk.Frame(root, bg=SPACE)
        row.pack(pady=10)
        self.spread = self.slider(row, "Distance from fair price ($)", .1, 2, .05, .8)
        self.lean = self.slider(row, "Lean quotes  (down to sell / up to buy)", -1.5, 1.5, .05, 0)
        self.go = tk.Label(row, bg=CYAN, fg=SPACE, font=("Menlo", 14, "bold"), padx=16, pady=9, cursor="hand2")
        self.go.bind("<Button-1>", lambda event: self.toggle())
        self.go.pack(side="left", padx=12)
        self.reset()

    def slider(self, parent, label, low, high, by, value):
        s = tk.Scale(parent, label=label, from_=low, to=high, resolution=by, orient="horizontal", length=270,
                     bg=SPACE, fg=WHITE, troughcolor=GRID, highlightthickness=0, font=("Menlo", 11))
        s.set(value)
        s.pack(side="left", padx=10)
        return s

    def reset(self, seed=None):
        self.rng = np.random.default_rng(seed)
        self.t, self.running = 0, False
        self.price = np.array([m.START_PRICE, m.START_PRICE])      # [you, Zen Bot]
        self.cash, self.q = np.zeros(2), np.zeros(2, int)
        self.zen = m.inventory_aware()
        self.log = {k: [] for k in ("price", "bid", "ask", "you", "zen", "buys", "sells")}
        self.go.config(text="Start")
        self.robot.config(text="[-_-]  Set your quotes and press Start.")
        self.draw()

    def toggle(self):
        if self.t >= m.STEPS:
            return self.reset()
        self.running = not self.running
        self.go.config(text="Pause" if self.running else "Resume")
        if self.running:
            self.tick()

    def tick(self):
        if not self.running:
            return
        self.advance()
        if self.t % 2 == 0 or self.t == m.STEPS:
            self.draw()
        if self.t < m.STEPS:
            self.root.after(110, self.tick)
        else:
            self.end()

    def advance(self):
        half, lean = self.spread.get(), self.lean.get()
        zen_bid, zen_ask = self.zen(self.q[1], 1 - self.t * m.DT)
        bid, ask = np.array([half - lean, float(zen_bid)]), np.array([half + lean, float(zen_ask)])
        luck = {k: np.repeat(v, 2) for k, v in m.random_step(self.rng, 1, True).items()}   # same luck for both
        old = self.price[0]
        self.price, self.cash, self.q, bought, sold = m.step(self.price, self.cash, self.q, bid, ask, luck)
        worth = self.cash + self.q * self.price
        for key, value in (("price", old), ("bid", old - bid[0]), ("ask", old + ask[0]), ("you", worth[0]), ("zen", worth[1])):
            self.log[key].append(value)
        if bought[0]:
            self.log["buys"].append((self.t, old - bid[0]))
        if sold[0]:
            self.log["sells"].append((self.t, old + ask[0]))
        self.t += 1
        mood = ("news" if luck["news"][0] else "long" if self.q[0] >= 6 else "short" if self.q[0] <= -6 else
                "calm" if self.t % 25 == 0 else None)
        if mood:
            face = {"news": "[O_O]", "calm": "[^_^]"}.get(mood, "[>_<]")
            self.robot.config(text=face + "  " + random.choice(LINES[mood]))

    def draw(self):
        self.figure.clear()
        left, right = self.figure.subplots(1, 2, width_ratios=[1.5, 1])
        x = range(len(self.log["price"]))
        left.plot(x, self.log["price"], color=WHITE, linewidth=1.4, label="Fair price")
        left.plot(x, self.log["bid"], color=BID, linewidth=.9, label="Your bid")
        left.plot(x, self.log["ask"], color=ASK, linewidth=.9, label="Your ask")
        for key, marker, color in (("buys", "^", BID), ("sells", "v", ASK)):
            if self.log[key]:
                left.scatter(*zip(*self.log[key]), marker=marker, color=color, s=30, zorder=3)
        style(left, "Space Coffee (arrows are your trades)")
        right.plot(x, self.log["you"], color=YELLOW, label="You")
        right.plot(x, self.log["zen"], color=CYAN, label="Zen Bot")
        style(right, "Profit ($)")
        for ax in (left, right):
            ax.set_xlim(0, m.STEPS)
            legend(ax, loc="best")
        self.figure.tight_layout()
        self.canvas.draw()
        worth = self.cash + self.q * self.price
        self.board.config(text=f"Tick {self.t}/{m.STEPS}    You: ${worth[0]:.2f}, holding {self.q[0]:+d}    "
                               f"Zen Bot: ${worth[1]:.2f}, holding {self.q[1]:+d}")

    def end(self):
        self.running = False
        you, zen = self.cash + self.q * self.price
        self.go.config(text="Play again")
        self.robot.config(text=f"[^_^]  You beat Zen Bot by ${you - zen:.2f}. It is updating its firmware." if you > zen
                          else f"[-_-]  Zen Bot wins by ${zen - you:.2f}. It feels nothing. You may feel something.")


if __name__ == "__main__":
    window = tk.Tk()
    Game(window)
    window.mainloop()
