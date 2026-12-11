"""Fastest maze solver: shortest 4-directional path from 'S' to 'E'.

Reads a batch of mazes from stdin, writes one answer per maze to stdout:
the minimum number of steps, or -1 if unreachable.

Input format:
    T                     number of mazes (1..64)
    R C                   per maze, 2 <= R, C <= 120
    R lines of C chars    '.' open, '#' wall, 'S' start, 'E' exit

Speed design (stdlib only, no network, no randomness):
  * One C-level ``bytes.split()`` parses the whole input.
  * The grid is flattened into a single ``bytearray`` padded with a one-cell
    wall border, so neighbour checks never need bounds tests or modulo.
  * Bidirectional BFS: two frontiers grow level by level, always expanding
    the smaller one first.  A single ``dist`` list encodes both sides by
    sign (positive = reached from S, negative = reached from E), so a
    meeting is detected with one list lookup per neighbour.
  * Queues are plain lists with head indexes (no deque overhead) and the
    four neighbour checks are unrolled (no tuple allocation per cell).
"""

import sys


def shortest(rows, R, C):
    """Minimum steps from 'S' to 'E' in one maze, or -1."""
    W = C + 2
    N = (R + 2) * W
    grid = bytearray(b"#" * N)
    s = -1
    e = -1
    for i, row in enumerate(rows):
        base = (i + 1) * W + 1
        grid[base:base + C] = row
        j = row.find(b"S")
        if j >= 0:
            s = base + j
        j = row.find(b"E")
        if j >= 0:
            e = base + j
    if s < 0 or e < 0:
        return -1

    # dist: 0 = unseen, +k = reached from S at distance k-1,
    # -k = reached from E at distance k-1.
    dist = [0] * N
    dist[s] = 1
    dist[e] = -1
    qs = [s]
    qt = [e]
    hs = 0
    ht = 0
    qsa = qs.append
    qta = qt.append

    while hs < len(qs) and ht < len(qt):
        if len(qs) - hs <= len(qt) - ht:
            # Expand one whole level from the S side.
            end = len(qs)
            while hs < end:
                cur = qs[hs]
                hs += 1
                d = dist[cur]
                nd = d + 1
                nb = cur - W
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:  # '#'
                        dist[nb] = nd
                        qsa(nb)
                elif dv < 0:
                    # S node at distance d-1 meets E node at -dv-1.
                    return d - dv - 1
                nb = cur + W
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:
                        dist[nb] = nd
                        qsa(nb)
                elif dv < 0:
                    return d - dv - 1
                nb = cur - 1
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:
                        dist[nb] = nd
                        qsa(nb)
                elif dv < 0:
                    return d - dv - 1
                nb = cur + 1
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:
                        dist[nb] = nd
                        qsa(nb)
                elif dv < 0:
                    return d - dv - 1
        else:
            # Expand one whole level from the E side.
            end = len(qt)
            while ht < end:
                cur = qt[ht]
                ht += 1
                d = dist[cur]
                nd = d - 1
                nb = cur - W
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:
                        dist[nb] = nd
                        qta(nb)
                elif dv > 0:
                    return dv - d - 1
                nb = cur + W
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:
                        dist[nb] = nd
                        qta(nb)
                elif dv > 0:
                    return dv - d - 1
                nb = cur - 1
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:
                        dist[nb] = nd
                        qta(nb)
                elif dv > 0:
                    return dv - d - 1
                nb = cur + 1
                dv = dist[nb]
                if dv == 0:
                    if grid[nb] != 35:
                        dist[nb] = nd
                        qta(nb)
                elif dv > 0:
                    return dv - d - 1
    return -1


def solve() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    t = int(next(it))
    out = []
    append = out.append
    for _ in range(t):
        r = int(next(it))
        c = int(next(it))
        rows = [next(it) for _ in range(r)]
        append(str(shortest(rows, r, c)))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    solve()
