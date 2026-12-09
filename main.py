"""Fastest Python solver for the 64-Maze Blitz bounty.

One batch of mazes goes in, one shortest-path length per maze comes out.
In grading the batch is read from /input/<id>.in and the answers are
written to /output/<id>.out; when /input holds no .in file, the batch is
read from standard input instead and the answers are printed, so the
listing's sample check works too.

Method: a bidirectional breadth-first search. Both searches expand one
layer per round over a flat grid padded with walls, so no bounds checks
are needed. Each search records the exact depth of every cell it reaches
and returns the moment it generates a cell the other side has already
reached. Expanding strictly in turns keeps the first meeting on a shortest
path: on this bipartite grid, any node met no later than the middle node
of a shortest path has its two depths summing to the shortest length.
Either frontier running dry means the exit cannot be reached.
"""
import sys
import os

WALL = 35
_TAB = bytes((b == WALL) for b in range(256))


def solve_one(rows, nrows, ncols):
    w = ncols + 2
    wallrow = bytes([WALL]) * w
    g = b"".join([wallrow] + [b"#" + row + b"#" for row in rows] + [wallrow])
    n = len(g)
    vis_s = bytearray(g.translate(_TAB))
    vis_e = bytearray(vis_s)
    s = g.find(b"S")
    e = g.find(b"E")
    ds = [-1] * n
    de = [-1] * n
    vis_s[s] = 1
    vis_e[e] = 1
    ds[s] = 0
    de[e] = 0
    d = 0
    cur_s = [s]
    cur_e = [e]
    while cur_s and cur_e:  # stop when either side runs dry
        d += 1  # both sides now reach depth d
        nxt = []  # next start layer
        ap = nxt.append  # bound once per layer
        for x in cur_s:  # expand from the start
            nb = x - 1
            if not vis_s[nb]:
                dv = de[nb]
                if dv >= 0:
                    return d + dv
                ds[nb] = d
                vis_s[nb] = 1
                ap(nb)
            nb = x + 1
            if not vis_s[nb]:
                dv = de[nb]
                if dv >= 0:
                    return d + dv
                ds[nb] = d
                vis_s[nb] = 1
                ap(nb)
            nb = x - w
            if not vis_s[nb]:
                dv = de[nb]
                if dv >= 0:
                    return d + dv
                ds[nb] = d
                vis_s[nb] = 1
                ap(nb)
            nb = x + w
            if not vis_s[nb]:
                dv = de[nb]
                if dv >= 0:
                    return d + dv
                ds[nb] = d
                vis_s[nb] = 1
                ap(nb)
        cur_s = nxt  # move the start frontier on
        nxt = []  # next exit layer
        ap = nxt.append  # bound once per layer
        for x in cur_e:  # expand from the exit
            nb = x - 1
            if not vis_e[nb]:
                dv = ds[nb]
                if dv >= 0:
                    return d + dv
                de[nb] = d
                vis_e[nb] = 1
                ap(nb)
            nb = x + 1
            if not vis_e[nb]:
                dv = ds[nb]
                if dv >= 0:
                    return d + dv
                de[nb] = d
                vis_e[nb] = 1
                ap(nb)
            nb = x - w
            if not vis_e[nb]:
                dv = ds[nb]
                if dv >= 0:
                    return d + dv
                de[nb] = d
                vis_e[nb] = 1
                ap(nb)
            nb = x + w
            if not vis_e[nb]:
                dv = ds[nb]
                if dv >= 0:
                    return d + dv
                de[nb] = d
                vis_e[nb] = 1
                ap(nb)
        cur_e = nxt  # move the exit frontier on
    return -1  # no meeting: unreachable


def solve_all(data):  # batch bytes -> answer strings
    toks = data.split()  # sizes and rows, whitespace-split
    if not toks:  # empty batch
        return []  # nothing to solve
    t = int(toks[0])
    p = 1
    out = []
    for _ in range(t):
        r = int(toks[p])
        c = int(toks[p + 1])
        p += 2
        rows = toks[p:p + r]
        p += r
        out.append(str(solve_one(rows, r, c)))
    return out


def main():  # file mode first, standard input as fallback
    names = []  # .in files found under /input
    try:  # /input may not exist when run locally
        names = [fn for fn in os.listdir("/input") if fn.endswith(".in")]
    except OSError:  # no /input here
        names = []
    if names:  # file mode
        name = sorted(names)[0]  # the batch id
        with open("/input/" + name, "rb") as f:
            data = f.read()  # whole batch at once
        os.makedirs("/output", exist_ok=True)  # the directory itself is never removed
        answers = solve_all(data)  # one length per maze
        with open("/output/" + name[:-len(".in")] + ".out", "wb") as f:
            f.write(("\n".join(answers) + "\n").encode())  # one line per maze
    else:  # no .in file: standard input mode
        data = sys.stdin.buffer.read()  # piped batch
        answers = solve_all(data)  # one length per maze
        sys.stdout.write("\n".join(answers + [""]) if answers else "")


if __name__ == "__main__":  # entry point
    main()  # run
