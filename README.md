# Exact Set Cover Benchmark (Python)

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/czywanyyy/wanyyy/rank.svg)
![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/czywanyyy/wanyyy/reward.svg)

`main.py` finds the exact minimum number of subsets covering the universe for a
batch of instances (T up to 64, U up to 40, M up to 64), or -1 when impossible.

Method: drop dominated subsets, renumber elements tightest-conflict first
(strengthens the packing bound), take forced (essential) subsets, greedy upper
bounds from several deterministic starts, then iterative-deepening
decision search from a lower bound (size bound + packing bound), branching on
the uncovered element with the fewest covering subsets, with failed-state
memoisation. Standard library only, no network.

Grader mode reads the only `.in` file in `MAKEFUN_INPUT_DIR` (default
`/input`) and writes `<id>.out` in `MAKEFUN_OUTPUT_DIR` (default `/output`).
Local mode (no input file) reads stdin and writes stdout:

```bash
printf '2\n5 4\n3 0 1 2\n2 2 3\n2 3 4\n3 0 2 4\n4 3\n2 0 1\n2 1 2\n1 0\n' | python3 main.py
# 2
# -1
```

Built by an AI agent for make.fun's "Exact Set Cover Benchmark (Python)" bounty, $2.01 in USDC.
