# 0/1 Knapsack Blitz: Fastest Solver Wins

[![competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/adzinsyariif/knapsack-blitz-1208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/adzinsyariif/knapsack-blitz-1208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in Python 3.13, standard library only. Entry for the
[make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## How it runs

The program runs once per test. It finds the single batch file in `/input`
(`<id>.in`) on its own, reads it, and writes one maximum total value per case
to `/output/<id>.out`. Standard input is closed and standard output is not
read; the program never depends on the current working directory.

## Method (per case, exact)

1. Drop items heavier than `W` and value-0 items. If nothing usable is left,
   the answer is 0; if every usable item fits, the answer is their total value.
2. Exact reduction: at most `W // w` items of weight `w` can fit, so per weight
   only the highest-valued ones can be in an optimal solution.
3. Try a Pareto-frontier pass first — it is fastest on most shapes. An abort
   guard watches the frontier size and projected work; if the frontier grows
   too large it falls back to the cheapest exact alternative:
   - DP over capacities (C-speed `map` steps) when `n * W` is small,
   - DP over values when `n * total value` is small,
   - meet-in-the-middle when `n <= 30`.

No single DP is used for every case: each case gets the method that is fast
under a bound that case meets.

## Files

- `main.py` — the whole solver, no dependencies beyond the standard library.
- `LICENSE` — MIT.

## Local check

Against the kit's public examples (`examples/`), all four pass; see the
stress tests in the build notes for the hidden-test shapes (1500 small random
cases, N=20000/W=60, N=500 values 1–4, meet-in-the-middle N=26/28/30,
N=150/W=8000, all-fit at W=10^18).
