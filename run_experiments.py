"""Run every experiment and save the numbers and charts in results/.   python run_experiments.py"""
import json

import numpy as np
from matplotlib.figure import Figure

import market as m
from theme import ASK, BID, CYAN, SPACE, YELLOW, legend, style

SESSIONS = 20_000


def main():
    out, half = {"sessions_per_setting": SESSIONS}, m.average_half_spread()
    robots = {"Stubborn Bot": m.fixed(half), "Zen Bot": m.inventory_aware()}

    # 1. Same average spread, same luck. Does watching inventory help?
    fig = Figure(figsize=(9, 4.2), facecolor=SPACE)
    ax = fig.add_subplot()
    for world, insiders in (("calm", False), ("insiders", True)):
        for name, robot in robots.items():
            profit, q, _ = m.simulate(robot, SESSIONS, seed=3000, insiders=insiders)
            out[f"{world}: {name}"] = m.summarize(profit, q)
            if not insiders:
                ax.hist(profit, bins=np.linspace(0, 120, 90), alpha=.65, label=name, color=ASK if "Stub" in name else CYAN)
    style(ax, "Same market, same luck: Zen Bot gets a much steadier profit")
    ax.set_xlabel("Profit per session ($)"); ax.set_ylabel("Sessions"); legend(ax)
    fig.tight_layout(); fig.savefig("results/robots.png", dpi=130)

    # 2. How wide should the spread be?
    spreads = np.round(np.arange(.1, 2.01, .1), 2)
    fig = Figure(figsize=(11, 4.2), facecolor=SPACE)
    ax = fig.add_subplot(1, 2, 1)
    for label, insiders, color in (("Calm market", False, BID), ("With insiders", True, ASK)):
        rows = [m.summarize(*m.simulate(m.fixed(s), SESSIONS // 4, seed=1, insiders=insiders)[:2]) for s in spreads]
        means = [r["mean"] for r in rows]
        ax.plot(spreads, means, "o-", color=color, label=label, markersize=4)
        out["best half-spread, " + label.lower()] = {"half_spread": float(spreads[int(np.argmax(means))]), "mean": max(means)}
    style(ax, "Too tight earns little, too wide scares customers away")
    ax.set_xlabel("Distance of each quote from fair price ($)"); ax.set_ylabel("Average profit ($)"); legend(ax)

    # 3. What does an inventory limit cost, and what does it buy?
    ax = fig.add_subplot(1, 2, 2)
    out["inventory limits (fixed quotes, insiders)"] = {}
    for limit in (1, 2, 3, 5, 8, 12, None):
        r = m.summarize(*m.simulate(m.fixed(half), SESSIONS // 4, seed=2, insiders=True, limit=limit)[:2])
        out["inventory limits (fixed quotes, insiders)"][str(limit)] = r
        ax.scatter(r["std"], r["mean"], color=YELLOW, s=45, zorder=3)
        ax.annotate("no limit" if limit is None else f"max {limit}", (r["std"], r["mean"]), xytext=(5, -11),
                    textcoords="offset points", color="white", fontsize=8)
    zen = out["insiders: Zen Bot"]
    ax.scatter(zen["std"], zen["mean"], color=CYAN, marker="*", s=170, zorder=4, label="Zen Bot, no limit")
    style(ax, "Inventory limits: less risk, less profit")
    ax.set_xlabel("Risk (standard deviation of profit, $)"); ax.set_ylabel("Average profit ($)"); legend(ax, loc="lower right")
    fig.tight_layout(); fig.savefig("results/tradeoffs.png", dpi=130)

    # 4. What if Zen Bot is wrong about the market?
    fig = Figure(figsize=(9, 4.2), facecolor=SPACE)
    ax = fig.add_subplot()
    out["Zen Bot with wrong beliefs (insiders)"] = {}
    for what, color in (("volatility", CYAN), ("demand", YELLOW)):
        points = []
        for wrong in (.5, .75, 1, 1.5, 2):
            belief = {"believed_sigma": m.SIGMA * wrong} if what == "volatility" else {"believed_k": m.K * wrong}
            r = m.summarize(*m.simulate(m.inventory_aware(**belief), SESSIONS, seed=3000, insiders=True)[:2])
            out["Zen Bot with wrong beliefs (insiders)"][f"{what} x{wrong}"] = r
            points.append((r["std"], r["mean"]))
            ax.annotate(f"x{wrong}", points[-1], xytext=(6, 5), textcoords="offset points", color=color, fontsize=8)
        ax.plot(*zip(*points), "o-", color=color, label=f"Wrong about {what}")
    stubborn = out["insiders: Stubborn Bot"]
    ax.scatter(stubborn["std"], stubborn["mean"], color=ASK, marker="X", s=90, label="Stubborn Bot", zorder=4)
    style(ax, "Zen Bot with bad information (x2 = believes double the truth)")
    ax.set_xlabel("Risk (standard deviation of profit, $)"); ax.set_ylabel("Average profit ($)"); legend(ax)
    fig.tight_layout(); fig.savefig("results/wrong_beliefs.png", dpi=130)

    with open("results/summary.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
