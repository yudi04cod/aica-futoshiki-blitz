"""Fast Futoshiki solver.

Domains are bitmasks (bit v-1 set means value v is still possible).
Propagation combines:
  * inequality arc consistency -- for a < b, a keeps only values below
    b's maximum and b keeps only values above a's minimum, so bounds
    travel through empty cells along chains of inequalities;
  * row/column all-different -- singleton values are removed from peers
    and hidden singles (a value that fits in only one cell of a unit)
    are assigned.
Search branches on the most constrained cell (fewest candidates,
highest degree as tie-break).
"""

import os
import sys

_LAYOUTS = {}


def _layout(n):
    """Peers and units for size n, cached across a batch."""
    got = _LAYOUTS.get(n)
    if got is not None:
        return got
    peers = []
    for i in range(n * n):
        r, c = divmod(i, n)
        ps = [r * n + cc for cc in range(n) if cc != c]
        ps += [rr * n + c for rr in range(n) if rr != r]
        peers.append(ps)
    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]
    _LAYOUTS[n] = (peers, units)
    return peers, units


def solve_one(n, givens, edges):
    """Return the solved grid as a list of n*n ints, or None."""
    cells = n * n
    full = (1 << n) - 1

    # below[v] = mask of values < v; above[v] = mask of values > v.
    below = [0] * (n + 2)
    above = [0] * (n + 2)
    for v in range(1, n + 1):
        below[v] = (1 << (v - 1)) - 1
        above[v] = full & ~((1 << v) - 1)

    peers, units = _layout(n)

    # less_than[a] = cells that must exceed a; greater_than[b] = cells
    # that must be below b.
    less_than = [[] for _ in range(cells)]
    greater_than = [[] for _ in range(cells)]
    for a, b in edges:
        less_than[a].append(b)
        greater_than[b].append(a)

    degree = [len(less_than[i]) + len(greater_than[i]) for i in range(cells)]

    def propagate(dom, queue):
        """Prune dom in place; queue holds recently changed cells."""
        in_queue = bytearray(cells)
        stack = []
        # Units whose cells changed since the last hidden-single scan;
        # only those can have gained a hidden single.
        dirty_units = set()
        for i in queue:
            r, c = divmod(i, n)
            dirty_units.add(r)
            dirty_units.add(n + c)
            if not in_queue[i]:
                in_queue[i] = 1
                stack.append(i)

        def narrow(i, mask):
            """Intersect dom[i] with mask. False means contradiction."""
            new = dom[i] & mask
            if new == dom[i]:
                return True
            if new == 0:
                return False
            dom[i] = new
            r, c = divmod(i, n)
            dirty_units.add(r)
            dirty_units.add(n + c)
            if not in_queue[i]:
                in_queue[i] = 1
                stack.append(i)
            return True

        while True:
            while stack:
                i = stack.pop()
                in_queue[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                lo = (d & -d).bit_length()        # smallest candidate
                hi = d.bit_length()               # largest candidate
                # i < b  =>  b must exceed i's minimum.
                keep = above[lo]
                for b in less_than[i]:
                    if not narrow(b, keep):
                        return False
                # a < i  =>  a must stay below i's maximum.
                keep = below[hi]
                for a in greater_than[i]:
                    if not narrow(a, keep):
                        return False
                # Singleton: its value leaves every peer.
                if d & (d - 1) == 0:
                    keep = full & ~d
                    for p in peers[i]:
                        if not narrow(p, keep):
                            return False
            # Queue drained: look for hidden singles in changed units.
            progressed = False
            scan = [units[u] for u in dirty_units]
            dirty_units.clear()
            for unit in scan:
                seen_once = 0   # values occurring in exactly one cell so far
                seen_twice = 0  # values occurring in two or more cells
                for i in unit:
                    d = dom[i]
                    seen_twice |= seen_once & d
                    seen_once |= d
                if seen_once != full:
                    return False  # some value has nowhere to go
                singles = seen_once & ~seen_twice
                if not singles:
                    continue
                for i in unit:
                    hit = dom[i] & singles
                    if hit and dom[i] != hit:
                        if hit & (hit - 1):
                            return False  # two hidden singles, one cell
                        if not narrow(i, hit):
                            return False
                        progressed = True
            if not progressed:
                return True

    def search(dom):
        # Pick the most constrained undecided cell.
        best = -1
        best_size = n + 1
        best_degree = -1
        for i in range(cells):
            d = dom[i]
            size = d.bit_count()
            if 1 < size < best_size or (
                size == best_size and size > 1 and degree[i] > best_degree
            ):
                best = i
                best_size = size
                best_degree = degree[i]
                if size == 2:
                    break  # no cell can be more constrained
        if best < 0:
            return dom  # every cell decided
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best]):
                solved = search(child)
                if solved is not None:
                    return solved
        return None

    dom = [full] * cells
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    if not propagate(dom, range(cells)):
        return None
    solved = search(dom)
    if solved is None:
        return None
    return [d.bit_length() for d in solved]


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            edges.append((r1 * n + c1, r2 * n + c2))
        grid = solve_one(n, givens, edges)
        for r in range(n):
            out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    # Grading: one batch file in /input, answer to /output/<id>.out.
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        result = solve_batch(data)
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
            fh.write(result)
        return
    # Local fallback: stdin -> stdout.
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
