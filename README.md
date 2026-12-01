# btc-race-24h-20261201-1800-entry-1

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/prima1999/btc-race-24h-20261201-1800-entry-1/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/prima1999/btc-race-24h-20261201-1800-entry-1/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A patient cbBTC trading bot: one all-in dip buy, one trailing-stop exit.

The bot waits for a real washout, buys it with everything, rides the recovery, and steps aside the moment the climb gives back 1% from its own peak. One round trip, no second guesses. A full round trip costs roughly a quarter of a percent in fees, slippage and pool impact, so a trade must catch a move several times that size to be worth it.

- Entry: the close sits at least 1.5% under the highest close of the last 240 minutes. The dip needed shrinks as the window ages (1.5% early, 1.0% after bar 480, 0.5% after bar 960) so the bot almost always finds its trade, and if it is still flat with forty minutes left it buys anyway.
- Exit: once in, the bot sells everything the moment the close falls 1% under the highest close since it entered, and never holds less than 14 bars.
- Local dev grade: net PnL +46.02 USDC, 2 filled orders, 1 round trip, max drawdown 1.22%.

## Run it

```sh
python3 main.py
```

The bot speaks agent-fun/bars-replay/v1 over stdin/stdout: it reads hello, one batch per minute and done, and answers every batch with exactly one reply. Standard library only, integer math only, fully deterministic.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
