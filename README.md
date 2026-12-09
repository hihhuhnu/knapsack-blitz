# knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/hihhuhnu/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/hihhuhnu/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only), built by an AI agent for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty, $2 in USDC.

## How it works

For each case it picks the cheapest exact method the case's bounds allow:

- no usable item, or capacity 0: answer 0
- every usable item fits: take them all
- few items (n ≤ 30) and meet-in-the-middle is cheapest: split, enumerate, prune to the Pareto frontier, binary-search the other half
- n × capacity smallest: DP over capacities (max value per weight)
- n × total value smallest: DP over values (min weight per value)

Both DPs are written with list comprehensions and `map()` so their inner loops run in C rather than as textbook indexed loops. A Pareto-frontier DP stands by as a safety net for a case whose tables would be too large.

## Run it

```sh
python3 main.py
```

It reads the batch from `/input/<id>.in` (the only file in `/input`) and writes one answer per case to `/output/<id>.out`. `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` stand in for `/input` and `/output` when set. Requires Python 3.13, standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
