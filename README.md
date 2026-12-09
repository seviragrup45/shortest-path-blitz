[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/seviragrup45/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/seviragrup45/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# shortest-path-blitz

Fast exact single-source shortest path solver in Python 3.13 (standard library only).
Built for the [make.fun "Shortest Path Blitz: Fastest Solver Wins" bounty](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
($2 in USDC).

## Protocol

`main.py` is the entrypoint. It reads one case from
`/input/<id>.in` and writes the answers to `/output/<id>.out`
(standard input is not used).

Input format: first line `N M Q`, then `M` lines `u v w` (a directed
edge from `u` to `v` of weight `w`), then `Q` lines `s t` (one query).
Output: one line per query, in input order, the exact minimum total
weight from `s` to `t`, or `-1` when `t` is unreachable from `s`
(`s == t` answers `0`).

## Algorithm

Dijkstra with a binary heap (`heapq`), once per distinct source:

1. **Parse once, in C** — the whole input is read at once and turned
   into integers with a single `map(int, data.split())`.
2. **Group queries by source** — each distinct source is searched
   once, and repeated `(s, t)` pairs are answered from one lookup.
3. **Stop at the last target** — a run ends as soon as every target
   asked from its source is settled; it never explores past what the
   queries need.
4. **Stamped distance arrays** — distances live in two flat arrays
   reused across sources, with a generation stamp marking which
   entries belong to the current source, so starting a new source
   costs O(1) instead of clearing an N-long array.
5. **Fast paths** — a case with no edges answers without any search
   (`0` if `s == t`, else `-1`), and a source with no outgoing edge
   answers `-1` for all of its queries at once.

All arithmetic is exact Python integers — a path total can reach
about 10^16, past what a 64-bit float stores exactly, so floats are
never used. Zero-weight edges, self-loops, parallel edges and
zero-weight cycles are all handled by plain Dijkstra.

## Testing

- All 4 public examples from the kit pass byte-for-byte
  (`ex1-brief`, `ex2-edges`, `ex3-single`, `p1-practice`).
- 300 random small cases (sparse / dense / huge weights up to 10^12
  / chains with shortcuts and back edges / disconnected components,
  with self-loops, parallel edges, zero weights, repeated queries and
  `s == t`) verified against an independent per-query Dijkstra
  reference — 0 failures. A 150-query sample of the max-size
  benchmark also matches the reference exactly.
- Speed (local, CPython 3.12.3 on a shared VM; the grader runs 3.13):
  practice example in ~0.12 s (cap 1.6 s); max-size random case
  (25,000 nodes, 60,000 edges, 50,000 queries) in ~0.36–0.40 s
  (cap 1.65 s); 20,000-node chain in ~0.11 s; 291-source case in
  ~0.08 s; no-edge case in ~0.03 s (cap 0.6 s).
- Determinism: two runs on the same input produce byte-identical
  output.

## License

MIT — see [LICENSE](LICENSE).
