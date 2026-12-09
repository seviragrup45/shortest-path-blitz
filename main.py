#!/usr/bin/env python3
"""Fast exact single-source shortest path solver.

Python 3.13, standard library only.  Written for the make.fun
"Shortest Path Blitz: Fastest Solver Wins" bounty.

File protocol (program/v1): the grader puts exactly one case file in
/input, named <id>.in, and expects the answers in /output/<id>.out.
Standard input is closed during grading and standard output is never
read, so this program only ever touches those two files.

Case format
-----------
    N M Q
    M lines:  u v w     (directed edge u -> v, integer weight w)
    Q lines:  s t       (one query)

Nodes are numbered 0..N-1, 0 <= w <= 10^12, and a case has at most
25,000 nodes, 60,000 edges and 50,000 queries.  The answer to a query
is the exact minimum total weight of a directed path from s to t, or
-1 when t is unreachable from s; s == t always answers 0.  Path totals
can reach about 10^16, past what a 64-bit float stores exactly, so
every distance here is a plain Python int -- floats are never used.

How it stays fast
-----------------
* The whole input is read at once and split into integers in one C
  loop (``map(int, data.split())``); no per-line parsing.
* Queries are bucketed by source, so Dijkstra runs once per distinct
  source instead of once per query, and repeated (s, t) pairs are
  answered from a single lookup.
* Each Dijkstra run stops the moment the last target asked from its
  source is settled -- it never explores past what the queries need.
* Distances live in two flat arrays reused across sources.  A
  generation stamp (``seen``) marks which entries belong to the
  current source, so starting a new source costs O(1) instead of
  clearing an N-long array.
* A case with no edges at all is answered without any search: every
  query is 0 if s == t and -1 otherwise.  A source with no outgoing
  edge likewise answers -1 for all of its queries at once.
"""

import os
import sys
from heapq import heappop, heappush

# Any real path total is far below this; it only has to exceed the
# largest reachable distance (a path of <= 24,999 edges of <= 10^12
# each is under 2.5 * 10**16, and the hidden tests stay near 10**16).
INF = 1 << 62


def find_paths():
    """Locate this run's input and output files.

    Returns (in_path, out_path), or (None, None) when /input holds no
    case file.  SHORTEST_INPUT / SHORTEST_OUTPUT override the paths
    for local testing only; the grader never sets them.
    """
    override = os.environ.get("SHORTEST_INPUT")
    if override:
        return override, os.environ.get("SHORTEST_OUTPUT", "out.out")
    try:
        names = sorted(os.listdir("/input"))
    except OSError:
        return None, None
    ins = [name for name in names if name.endswith(".in")]
    if not ins:
        return None, None
    case_id = ins[0][:-3]
    return (os.path.join("/input", ins[0]),
            os.path.join("/output", case_id + ".out"))


def run_source(adj, dist, seen, mark, src, need):
    """Dijkstra from src; fill need[target] with the exact distance.

    ``need`` maps each wanted target to the list of answer slots that
    ask for it.  A target left in ``need`` with value None is
    unreachable.  The heap walk ends as soon as every wanted target
    has been popped with its final distance.
    """
    push = heappush
    pop = heappop
    dist[src] = 0
    seen[src] = mark
    heap = [(0, src)]
    left = len(need)
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue  # an older, worse entry for u
        slots = need.get(u)
        if slots is not None:
            for slot in slots:
                slot[0] = d
            del need[u]
            left -= 1
            if left == 0:
                return
        for v, w in adj[u]:
            nd = d + w
            if seen[v] != mark or nd < dist[v]:
                seen[v] = mark
                dist[v] = nd
                push(heap, (nd, v))


def solve(nums):
    """Answer one case given as a flat list of integers."""
    n = nums[0]
    m = nums[1]
    q = nums[2]
    i = 3

    # --- build the adjacency lists -------------------------------------
    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        adj[u].append((v, nums[i + 2]))
        i += 3

    # --- bucket the queries by source ----------------------------------
    # out[k] is the answer slot (a one-element list) for query k, so a
    # distance found once can be written into every duplicate query.
    out = [[-1] for _ in range(q)]
    per_source = {}
    for k in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s == t:
            out[k][0] = 0
            continue
        bucket = per_source.get(s)
        if bucket is None:
            per_source[s] = [(t, out[k])]
        else:
            bucket.append((t, out[k]))

    if not per_source:
        return [slot[0] for slot in out]

    # --- one Dijkstra per distinct source ------------------------------
    if m == 0:
        return [slot[0] for slot in out]  # every s != t is unreachable

    dist = [0] * n
    seen = [0] * n
    mark = 0
    for src, pairs in per_source.items():
        if not adj[src]:
            continue  # nothing leaves src: all its answers stay -1
        mark += 1
        need = {}
        for t, slot in pairs:
            first = need.get(t)
            if first is None:
                need[t] = [slot]
            else:
                first.append(slot)
        run_source(adj, dist, seen, mark, src, need)

    return [slot[0] for slot in out]


def main():
    in_path, out_path = find_paths()
    if in_path is None:
        raw = sys.stdin.buffer.read()
    else:
        with open(in_path, "rb") as handle:
            raw = handle.read()

    nums = list(map(int, raw.split()))
    answers = solve(nums) if nums else []

    text = "\n".join(map(str, answers))
    if answers:
        text += "\n"
    if in_path is None:
        sys.stdout.write(text)
        return
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w") as handle:
        handle.write(text)


if __name__ == "__main__":
    main()
