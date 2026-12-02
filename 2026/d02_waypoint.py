#!/usr/bin/env python3

import sys

PATTERN='roygbv'

def find_distances():
    LP = len(PATTERN)
    dists = {}
    for i,start in enumerate(PATTERN):
        for j,end in enumerate(PATTERN):
            dists[start,end] = (j-i) if i < j else (j+LP-i)
    return dists

def sort_prog(prog):
    counts = {ch:0 for ch in PATTERN}
    for ch in prog:
        counts[ch] += 1
    char_order = PATTERN[0] + PATTERN[:0:-1]
    output = []
    for ch in char_order:
        output += counts[ch]*[ch]
    return output

def total_distance(prog, dists):
    cur = 'r'
    distance = 0
    for pos in prog:
        distance += dists[cur,pos]
        cur = pos
    return distance

def main():
    prog = sys.stdin.read().strip()
    dists = find_distances()
    print(total_distance(prog, dists))
    print(total_distance(sort_prog(prog), dists))


if __name__ == '__main__':
    main()
