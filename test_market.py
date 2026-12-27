import numpy as np
import pytest
import market as m

QUIET = {"buyer": np.array([1.0]), "seller": np.array([1.0]), "news": np.array([0.0]), "wiggle": np.array([0.0])}


def one(**luck):
    return m.step(np.array([100.0]), np.zeros(1), np.zeros(1, int), np.array([.5]), np.array([.5]), {**QUIET, **luck})


def test_buy_and_sell_earns_the_spread():
    price, cash, q, _, _ = one(buyer=np.array([0.0]), seller=np.array([0.0]))
    assert cash[0] == pytest.approx(1.0) and q[0] == 0


def test_insider_makes_us_lose():
    price, cash, q, _, sold = one(news=np.array([1.5]))
    assert sold[0] and (cash + q * price)[0] == pytest.approx(.5 - 1.5)


def test_inventory_limit_is_respected():
    assert m.simulate(m.fixed(.3), 300, insiders=True, limit=3)[2].max() <= 3


def test_long_inventory_lowers_both_quotes():
    bid, ask = m.inventory_aware()(np.array([5]), 1.0)
    assert bid[0] > ask[0]


def test_nobody_trades_if_quotes_are_absurd():
    profit, q, _ = m.simulate(m.fixed(50), 200)
    assert (q == 0).all() and (profit == 0).all()


def test_average_profit_matches_theory_for_fixed_quotes():
    d = .7       # expected profit = 2 sides * steps * chance * d
    profit, _, _ = m.simulate(m.fixed(d), 20_000, seed=2)
    theory = 2 * m.A * np.exp(-m.K * d) * d
    assert abs(profit.mean() - theory) < 4 * profit.std() / np.sqrt(20_000)
