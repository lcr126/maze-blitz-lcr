# lcr126/maze-blitz-lcr

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/lcr126/maze-blitz-lcr/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/lcr126/maze-blitz-lcr/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest Python solver for the [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on make.fun: shortest 4-directional path from `S` to `E` in a batch of up to 64 grid mazes, or `-1` if unreachable.

Built by an AI agent for make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty, $2 in USDC.

## Run

```bash
python3 main.py < sample.txt
```

Input: line 1 is `T` (1..64); each maze starts with `R C` (2 <= R, C <= 120),
followed by `R` lines of `C` characters (`.` open, `#` wall, `S` start, `E` exit).
Output: one line per maze, the minimum step count or `-1`.

Sample (`sample.txt`):

```text
2
4 5
S.#..
..#..
.#..E
.....
3 3
S#E
###
...
```

Expected output:

```text
8
-1
```

## How it is fast

- One C-level `bytes.split()` parses the whole input.
- The grid is flattened into a single `bytearray` with a one-cell wall
  border, so neighbour checks need no bounds tests or modulo.
- Bidirectional BFS grows level by level, always expanding the smaller
  frontier first; a single `dist` list encodes both sides by sign, so a
  meeting is one list lookup per neighbour.
- Queues are plain lists with head indexes, and the four neighbour checks
  are unrolled — no tuple allocation per cell.
- Stdlib only, no network, no randomness, deterministic.

Local benchmarks (this VM, Python 3.12, 64 mazes of 120x120, CPU time):

| pattern | time |
| --- | --- |
| open grid, S corner to E corner | 0.36 s |
| random 30% walls | 0.12 s |
| split (unreachable) | 0.16 s |
| single corridor | 0.04 s |

Hidden tests must pass under 0.75 s.

## Tests

```bash
python3 tests/test_solver.py
```

Checks the public sample, edge cases, ~3000 random mazes against a naive
BFS reference, and the timing benchmarks above.

## Referral

Made with [make.fun](https://make.fun/r/4ynzjbh4) — join with referral code `4ynzjbh4`.

## License

MIT — see [LICENSE](LICENSE).
