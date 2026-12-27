"""
market.py - a simulated market and the robots that trade in it. No graphics here.

The model is the one from Avellaneda & Stoikov (2008), "High-frequency trading
in a limit order book":
    * the fair price wanders randomly (volatility SIGMA per session)
    * a market maker posts a bid (will buy) and an ask (will sell)
    * the further a quote is from the fair price, the fewer customers take it:
          chance of a trade in one step = A * exp(-K * distance) * DT
    * at the end, leftover inventory is valued at the fair price

One addition: INSIDERS. Now and then news is about to move the price, and an
insider trades with us first if our quote is about to be wrong. This is
"adverse selection", the reason real market makers cannot quote too tightly.

Every simulation is one column of an array, so thousands run at once.
"""
import numpy as np

START_PRICE, SIGMA = 100.0, 2.0
STEPS = 200
DT = 1 / STEPS
A, K = 140.0, 1.5
NEWS_CHANCE, NEWS_SIZE = 0.03, 1.5       # chance per step, and how far the price jumps


# ------------------------------------------------------------- strategies
# A strategy takes (inventory, time left) and returns (bid distance, ask distance).
def fixed(half_spread):
    """Same distance on both sides, whatever happens."""
    def quote(q, left):
        d = np.full(np.shape(q), half_spread, dtype=float)
        return d, d
    return quote


def inventory_aware(gamma=0.1, believed_sigma=SIGMA, believed_k=K):
    """
    Avellaneda-Stoikov quotes. Holding too much? Shift both quotes down, so
    people buy from us and stop selling to us. gamma = how much we hate risk.
    The robot acts on what it BELIEVES about the market, which can be wrong.
    """
    def quote(q, left):
        risk = gamma * believed_sigma ** 2 * left
        half = risk / 2 + np.log(1 + gamma / believed_k) / gamma
        return half + q * risk, half - q * risk
    return quote


def average_half_spread(gamma=0.1):
    """The fixed spread that matches the inventory-aware robot on average."""
    left = np.arange(STEPS, 0, -1) * DT
    return float(np.mean(gamma * SIGMA ** 2 * left / 2 + np.log(1 + gamma / K) / gamma))


# ----------------------------------------------------------------- market
def random_step(rng, n, insiders):
    """All the luck for one step. Shared by every robot, so comparisons are fair."""
    news = (rng.random(n) < NEWS_CHANCE) * rng.choice([-1, 1], n) * NEWS_SIZE if insiders else np.zeros(n)
    return {"buyer": rng.random(n), "seller": rng.random(n), "news": news,
            "wiggle": SIGMA * np.sqrt(DT) * rng.standard_normal(n)}


def step(price, cash, q, bid_dist, ask_dist, luck, limit=None):
    """One moment in the market. Returns (price, cash, inventory, bought, sold)."""
    bought = luck["seller"] < A * np.exp(-K * bid_dist) * DT
    sold = luck["buyer"] < A * np.exp(-K * ask_dist) * DT
    bought = bought | (luck["news"] < -bid_dist)     # insider dumps on us before bad news
    sold = sold | (luck["news"] > ask_dist)          # insider buys from us before good news
    if limit is not None:                            # at the limit, stop quoting that side
        bought, sold = bought & (q < limit), sold & (q > -limit)
    cash = cash - bought * (price - bid_dist) + sold * (price + ask_dist)
    return price + luck["wiggle"] + luck["news"], cash, q + bought.astype(int) - sold.astype(int), bought, sold


def simulate(strategy, n=2000, seed=0, insiders=False, limit=None):
    """Run n trading sessions. Returns final profit, final inventory and biggest inventory."""
    rng = np.random.default_rng(seed)
    price, cash, q, biggest = np.full(n, START_PRICE), np.zeros(n), np.zeros(n, int), np.zeros(n, int)
    for t in range(STEPS):
        bid_dist, ask_dist = strategy(q, 1 - t * DT)
        price, cash, q, _, _ = step(price, cash, q, bid_dist, ask_dist, random_step(rng, n, insiders), limit)
        biggest = np.maximum(biggest, np.abs(q))
    return cash + q * price, q, biggest


def summarize(profit, q):
    return {"mean": float(profit.mean()), "margin": float(1.96 * profit.std() / np.sqrt(len(profit))),
            "std": float(profit.std()), "worst_5_percent": float(np.quantile(profit, .05)),
            "inventory_std": float(q.std()), "profit_per_risk": float(profit.mean() / profit.std())}
