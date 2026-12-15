"""Dragon curve from paper folding: exact checks (integer arithmetic).
1) Simulate folding a strip in half n times in the same direction (stack model), record each crease's fold direction
   (valley/mountain seen from one face), then open every crease to exactly 90 degrees -> polyline.
2) Compare with the copy-rotate construction used for animation: S_{k+1} = S_k + rot90(reverse S_k) about the end point.
3) Check: 2^n segments, 2^n-1 creases, no edge used twice (never overlaps), turn sequence = regular paperfolding sequence."""
import json, sys

def fold_creases(n):
    # strip of 2^n unit cells; stack = list of (cell index, facing up?) bottom->top for each packet column.
    # Track for each crease between cell i and i+1 the turn sign when the strip is opened (+1 left / -1 right walking from cell 0).
    N = 2**n
    # packet: list of columns; each column is a stack (bottom->top) of (cell, flipped)
    cols = [[(i, False)] for i in range(N)]
    turn = [0]*(N-1)
    while len(cols) > 1:
        h = len(cols)//2
        left, right = cols[:h], cols[h:]
        # fold right half up and over onto left: column j of right -> column h-1-j' reversed and flipped, placed on top
        new = []
        for j in range(h):
            src = right[h-1-j]
            new.append(left[j] + [(c, not f) for c, f in reversed(src)])
        # crease between column h-1 and h: cells adjacent across the crease
        for L, (c1, f1) in enumerate(left[h-1]):
            c2, f2 = right[0][L]
            assert abs(c1-c2) == 1 and f1 == f2
            # the right half swings toward the face that currently points up -> fold toward that face
            turn[min(c1, c2)] = 1 if not f1 else -1
        cols = new
    return turn

def polyline(turn):
    x, y, dx, dy = 0, 0, 1, 0
    pts = [(0, 0)]; x, y = 1, 0; pts.append((x, y))
    for t in turn:
        dx, dy = (-dy, dx) if t > 0 else (dy, -dx)
        x += dx; y += dy; pts.append((x, y))
    return pts

def copy_rotate(n):
    pts = [(0, 0), (1, 0)]
    for _ in range(n):
        ex, ey = pts[-1]
        # rotate reversed copy by +90 (CCW) about end point; sign choice is a mirror only
        new = [(ex - (py - ey), ey + (px - ex)) for px, py in reversed(pts[:-1])]
        pts = pts + new
    return pts

def turns_of(pts):
    out = []
    for i in range(1, len(pts)-1):
        ax, ay = pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]
        bx, by = pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]
        out.append(1 if ax*by - ay*bx > 0 else -1)
    return out

def paperfolding(m):  # regular paperfolding sequence, k=1..m: write k = 2^a*(2b+1); term = 1 if b even else -1
    s = []
    for k in range(1, m+1):
        while k % 2 == 0: k //= 2
        s.append(1 if (k % 4) == 1 else -1)
    return s

res = {}
for n in range(1, 16):
    cr = copy_rotate(n)
    tc = turns_of(cr)
    edges = set()
    dup = 0
    for a, b in zip(cr, cr[1:]):
        e = (min(a, b), max(a, b))
        dup += e in edges; edges.add(e)
    pf = paperfolding(2**n - 1)
    same_pf = (tc == pf) or (tc == [-v for v in pf])
    if n <= 12:
        tf = fold_creases(n)
        same_fold = (tf == tc) or (tf == [-v for v in tc]) or (tf[::-1] == tc) or ([-v for v in tf[::-1]] == tc)
    else:
        same_fold = None
    res[n] = dict(segments=len(cr)-1, creases=len(tc), dup_edges=dup, paperfolding=same_pf, physical_fold_match=same_fold)
    print(n, res[n])
json.dump(res, open('verify.json', 'w'), indent=1)
