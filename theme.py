"""Deep space trading screen: green bids, red asks, electric cyan robots."""
SPACE, PANEL, GRID = "#0A0E27", "#141A3C", "#2A3266"
BID, ASK, CYAN, YELLOW, WHITE = "#2EE59D", "#FF4D6D", "#4CC9F0", "#FFD166", "#E8ECFF"


def style(ax, title):
    ax.set_facecolor(PANEL)
    ax.set_title(title, color=CYAN, fontsize=11, fontweight="bold")
    ax.tick_params(colors=WHITE, labelsize=8)
    ax.xaxis.label.set_color(WHITE)
    ax.yaxis.label.set_color(WHITE)
    ax.grid(color=GRID, linewidth=.6)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def legend(ax, **kw):
    ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=WHITE, fontsize=8, **kw)
