# ★ Market Maker 3000

It is the future. You run the only Space Coffee stand on the exchange, and a very calm robot wants your job.

![Gameplay](results/gameplay.png)

## What it does
A market maker offers to buy (bid) and sell (ask) at the same time and earns the gap. The danger is getting stuck with too much inventory when the price moves, or trading with someone who knows the news first.
- **Play** against Zen Bot in the same market with the same luck.
- **Simulate** thousands of sessions at once to compare strategies.

## Results (20,000 sessions each)
**Stubborn Bot** always quotes the same distance from the fair price. **Zen Bot** uses the Avellaneda-Stoikov (2008) formula, which shifts its quotes to get rid of inventory.

| Market | Robot | Average profit | Risk (std. dev.) |
|---|---|---|---|
| Calm | Stubborn Bot | $68.10 | $13.29 |
| Calm | Zen Bot | $64.93 | $6.52 |
| With insiders | Stubborn Bot | $64.77 | $25.97 |
| With insiders | Zen Bot | $61.44 | $8.45 |

**With insiders around, managing inventory cut risk by 67% and cost 5% of the profit.**

![Robots](results/robots.png)
![Tradeoffs](results/tradeoffs.png)

## What if the robot is wrong?
In real life nobody hands you the true volatility. So I gave Zen Bot bad information, with insiders in the market:

| Zen Bot believes volatility is | Average profit | Risk |
|---|---|---|
| half the truth | $64.17 | $11.86 |
| correct | $61.44 | $8.45 |
| double the truth | $50.34 | $7.02 |

Even when it was wrong by a factor of two, its risk stayed at least 54% below Stubborn Bot's $25.97. Overestimating volatility cost far more profit than underestimating it.

![Wrong beliefs](results/wrong_beliefs.png)

## Run it
```
pip install -r requirements.txt
python app.py               # play
python run_experiments.py   # repeat the experiments (a few seconds)
python -m pytest            # tests
```

## How it works
- The fair price is a random walk. Customers become exponentially rarer as a quote moves away from it.
- Zen Bot's quotes shift by `inventory × gamma × sigma² × time left`. Too much coffee means lower prices, so people buy from it and stop selling to it.
- Insiders trade just before a price jump, but only when a quote is about to be wrong. That is adverse selection.

## Limits
This is a model, not real market data. There are no fees or competitors, and each trade is one unit. The profits say nothing about real trading.

Reference: M. Avellaneda and S. Stoikov, "High-frequency trading in a limit order book", *Quantitative Finance*, 2008.
