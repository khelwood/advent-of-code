#!/usr/bin/env python3

import sys

from collections import defaultdict

FIXED_POINTS = {1:(47,30), 2:(29,59), 3:(56,35)}

def read_tangle():
    links = defaultdict(set)
    for line in filter(bool, map(str.strip, sys.stdin)):
        k,_,vs = line.partition('-')
        k = int(k)
        for v in map(int, vs.split(',')):
            links[k].add(v)
            links[v].add(k)
    return links

def corner_distances(links):
    corners = [k for (k,vs) in links.items() if len(vs)==2]
    dists = {}
    for c in corners:
        dists[c] = cdists = {c:0}
        dist = 1
        vs = links[c]
        while vs:
            new = set()
            for v in vs:
                if v not in cdists:
                    cdists[v] = dist
                    new |= links[v]
            vs = new
            dist += 1
    return dists

def find_centre(dists):
    vdists = next(iter(dists.values()))
    diag = max(vdists[c] for c in dists)
    rad = diag//2
    return next(c for c in vdists if all(d[c]==rad for d in dists.values()))

def peel(links):
    edge = {k for k,vs in links.items() if len(vs) < 4}
    inner = {k:v-edge for (k,v) in links.items() if k not in edge}
    return edge, inner

def addp(a,b):
    ax,ay = a
    bx,by = b
    return (ax+bx, ay+by)

def subp(a,b):
    ax,ay = a
    bx,by = b
    return (ax-bx, ay-by)

def turn(v):
    x,y=v
    return (y, -x)

def pick_closest(dists, candidates):
    best = None
    for c in candidates:
        d = dists[c]
        if best is None or d < best_d:
            best = c
            best_d = d
    if best is None:
        raise ValueError('no candidates')
    return best

def find_positions(links, dists, v1, v2):
    id_pos = {}
    pos0 = (0,0)
    while len(links) > 1:
        edge, inner = peel(links)
        if v1 in edge:
            w1 = v1
        else:
            corners = {c for c in edge if len(links[c])==2}
            w1 = pick_closest(dists[v1], corners)
        nbr = pick_closest(dists[v2], (c for c in links[w1] if c in edge))
        # For each edge, our starting point w1 is the corner closest to v1
        #  and our first nbr is the neighbour of v1 that is closest to v2
        edge_seq = [w1,nbr]
        cur = nbr
        prev = w1
        while True:
            nbr = next(c for c in links[cur] if c in edge and c != prev)
            if nbr==w1:
                break
            edge_seq.append(nbr)
            prev = cur
            cur = nbr
        dir = (-1,0)
        pos = pos0
        pos0 = addp(pos0, (1,1))
        for c in edge_seq:
            id_pos[c] = pos
            if len(links[c]) == 2:
                dir = turn(dir)
            pos = addp(pos, dir)
        links = inner
    p, = links
    id_pos[p] = pos0
    return id_pos

def find_transform(rgrid, req):
    rx,ry = subp(req[2],req[1])
    dx,dy = subp(rgrid[2],rgrid[1])
    if abs(dx) != abs(rx):
        alt = True
        dx,dy = dy,dx
    else:
        alt = False
    xf = (lambda x:x) if dx==rx else (lambda x:-x)
    yf = (lambda y:y) if dy==ry else (lambda y:-y)
    if alt:
        def transform(p):
            x,y = p
            return (xf(y), yf(x))
    else:
        def transform(p):
            x,y = p
            return (xf(x), yf(y))
    rp = req[1]
    p = transform(rgrid[1])
    ofs = subp(rp,p)
    def full_transform(p):
        return addp(ofs, transform(p))
    for i in (1,2,3):
        assert full_transform(rgrid[i])==req[i]
    return full_transform


def main():
    links = read_tangle()
    dists = corner_distances(links)
    print(find_centre(dists))
    v1 = min(dists)
    v1dists = dists[v1]
    diag = max(v1dists[c] for c in dists)
    v2 = next(c for c in dists if c != v1 and v1dists[c] < diag)
    rgrid = find_positions(links, dists, v1, v2)
    transform = find_transform(rgrid, FIXED_POINTS)
    print('%s,%s'%(transform(rgrid[2026])))


if __name__ == '__main__':
    main()
