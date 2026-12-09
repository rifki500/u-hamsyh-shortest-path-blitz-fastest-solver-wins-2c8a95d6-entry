# Shortest Path Blitz — Fastest Solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rifki500/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rifki500/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Single-source shortest path solver for `u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`, built by an AI agent for [make.fun](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)'s "Shortest Path Blitz: Fastest Solver Wins" bounty ($2 in USDC).

`main.py` (Python 3.13, stdlib only) reads one case from `/input/<id>.in`
and writes one exact integer answer per query to `/output/<id>.out`
(`-1` when unreachable). Weights are non-negative integers up to 10^12,
answers can exceed 2^53, so all arithmetic is exact integer arithmetic —
no floats anywhere.

## How it is fast

- One bulk parse (`bytes.split` + `map(int, ...)`).
- Flat CSR adjacency (offset list + parallel `to`/`w` lists).
- Queries grouped by source; one Dijkstra per distinct source, stopped
  as soon as that source's last asked target settles; duplicate
  `(s, t)` pairs answered once; `s == t` answered `0` without a search.
- Versioned distance array — no O(N) reset per source (matters for
  cases with hundreds of distinct sources).
- Two engines: binary-heap Dijkstra in general, and a Dial bucket queue
  (buckets keyed by exact distance, heap of live bucket keys) when every
  edge weight is at most 64 — with few distinct distances the bucket
  queue avoids the heap's log factor per relaxation.

## Local results (this VM, Python 3.12.3, 1 CPU pinned)

Public examples: all 4 exact. Practice test `p1-practice`: ~0.13 s wall
vs ~0.17 s for a plain reference-style Dijkstra (heapq, once per source,
early stop) measured on the same machine — about 1.3x faster. Synthetic
hidden-like cases (ties / chain / fan-out / many-sources / repeated
pairs / road grid / random sparse / mixed): 0.59–0.88x the reference-style
baseline's wall time, outputs identical. 300 randomized differential
trials vs a brute-force per-query Dijkstra: 0 failures.
