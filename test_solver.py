"""Tests for main.py: correctness vs a naive BFS reference + timing.

Run:  python3 tests/test_solver.py
"""

import random
import subprocess
import sys
import time
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from main import shortest  # noqa: E402


def naive(rows, R, C):
    """Plain 2D BFS with a deque; the obviously-correct reference."""
    grid = [bytearray(r) for r in rows]
    s = e = None
    for i in range(R):
        for j in range(C):
            if grid[i][j] == 83:  # 'S'
                s = (i, j)
            elif grid[i][j] == 69:  # 'E'
                e = (i, j)
    if s is None or e is None:
        return -1
    dist = [[-1] * C for _ in range(R)]
    dq = deque([s])
    dist[s[0]][s[1]] = 0
    while dq:
        x, y = dq.popleft()
        d = dist[x][y]
        if (x, y) == e:
            return d
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < R and 0 <= ny < C and grid[nx][ny] != 35 and dist[nx][ny] < 0:
                dist[nx][ny] = d + 1
                dq.append((nx, ny))
    return -1


def gen_maze(rng, R, C, wall_p, mode="random"):
    cells = []
    for _ in range(R):
        row = bytearray(b"." * C)
        for j in range(C):
            if rng.random() < wall_p:
                row[j] = 35
        cells.append(row)
    if mode == "split":  # vertical wall column -> unreachable
        mid = C // 2
        for i in range(R):
            cells[i][mid] = 35
    elif mode == "corridor":  # single winding corridor, rest walls
        for i in range(R):
            for j in range(C):
                cells[i][j] = 35
        x = y = 0
        cells[0][0] = 46
        while x < R - 1 or y < C - 1:
            if x < R - 1 and (y == C - 1 or rng.random() < 0.5):
                x += 1
            else:
                y += 1
            cells[x][y] = 46
    # place S and E on open cells
    opens = [(i, j) for i in range(R) for j in range(C) if cells[i][j] == 46]
    if len(opens) < 2:
        return None
    (si, sj), (ei, ej) = rng.sample(opens, 2)
    cells[si][sj] = 83
    cells[ei][ej] = 69
    return [bytes(r) for r in cells]


def batch_input(mazes):
    parts = [str(len(mazes))]
    for rows in mazes:
        parts.append(f"{len(rows)} {len(rows[0])}")
        parts.extend(r.decode() for r in rows)
    return "\n".join(parts) + "\n"


def test_sample():
    sample = (
        "2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n"
    )
    p = subprocess.run(
        [sys.executable, str(ROOT / "main.py")],
        input=sample.encode(), capture_output=True,
    )
    assert p.returncode == 0, p.stderr
    assert p.stdout.decode().split() == ["8", "-1"], p.stdout
    print("sample: ok (8, -1)")


def test_random():
    rng = random.Random(20261211)
    n = 0
    for trial in range(3000):
        R = rng.randint(2, 30)
        C = rng.randint(2, 30)
        mode = rng.choice(["random", "random", "random", "split", "corridor"])
        wall_p = rng.choice([0.0, 0.1, 0.3, 0.5, 0.7])
        rows = gen_maze(rng, R, C, wall_p, mode)
        if rows is None:
            continue
        got = shortest(rows, R, C)
        want = naive(rows, R, C)
        assert got == want, (R, C, mode, wall_p, rows, got, want)
        n += 1
    print(f"random vs naive: {n} cases ok")


def test_edge():
    cases = [
        ([b"SE"], 1, 2, 1),
        ([b"S#", b"#E"], 2, 2, -1),
        ([b"S.", b".E"], 2, 2, 2),
        ([b"S" + b"." * 119, b"." * 119 + b"E"], 2, 120, 120),
        ([b"S#E"], 1, 3, -1),
    ]
    for rows, R, C, want in cases:
        got = shortest(rows, R, C)
        assert got == want, (rows, got, want)
    print("edge cases: ok")


def bench(name, mazes):
    import resource
    data = batch_input(mazes).encode()
    # warmup
    subprocess.run([sys.executable, str(ROOT / "main.py")],
                   input=data, capture_output=True)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, str(ROOT / "main.py")],
                       input=data, capture_output=True)
    wall = time.perf_counter() - t0
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = ((after.ru_utime + after.ru_stime)
           - (before.ru_utime + before.ru_stime))
    assert p.returncode == 0, p.stderr
    answers = p.stdout.decode().split()
    assert len(answers) == len(mazes), (len(answers), len(mazes))
    print(f"{name}: {len(mazes)} mazes in {cpu:.3f}s CPU / {wall:.3f}s wall "
          f"({cpu / len(mazes) * 1000:.1f} ms/maze), answers sample {answers[:4]}")
    return cpu


def test_timing():
    rng = random.Random(99)
    big = 120
    open_mazes = []
    for _ in range(64):
        rows = [bytearray(b"." * big) for _ in range(big)]
        rows[0][0] = 83
        rows[big - 1][big - 1] = 69
        open_mazes.append([bytes(r) for r in rows])
    bench("open 120x120 S corner -> E corner", open_mazes)

    walled = []
    for _ in range(64):
        rows = gen_maze(rng, big, big, 0.3, "random")
        walled.append(rows)
    bench("random 30% walls 120x120", walled)

    split = []
    for _ in range(64):
        rows = gen_maze(rng, big, big, 0.0, "split")
        split.append(rows)
    bench("unreachable split 120x120", split)

    corr = []
    for _ in range(64):
        rows = gen_maze(rng, big, big, 0.0, "corridor")
        corr.append(rows)
    bench("corridor 120x120", corr)


if __name__ == "__main__":
    test_sample()
    test_edge()
    test_random()
    test_timing()
    print("ALL TESTS PASSED")
