#!/usr/bin/env python3

import sys

from collections import defaultdict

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

def main():
    links = read_tangle()
    dists = corner_distances(links)
    print(find_centre(dists))

if __name__ == '__main__':
    main()
