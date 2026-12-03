#!/usr/bin/env python3

import sys

def pairs(values):
    lv = len(values)
    for i,a in enumerate(values):
        for j in range(i+1, lv):
            yield a, values[j]

def count_squares(rows, trees):
    num = 0
    for y0,row in enumerate(rows):
        for x0,x1 in pairs(row):
            y1 = y0 + x1 - x0
            if (x0,y1) in trees and (x1,y1) in trees:
                num += 1
    return num

def count_tilted_squares(trees):
    # Each square has an upper edge that is either horizontal or slopes down
    # so we check each pair of points to see if it is such an edge
    num = 0
    for (x0,y0),(x1,y1) in pairs(list(trees)):
        if x0 > x1:
            x0,y0, x1,y1 = x1,y1, x0,y0
        if x0 >= x1 or y0 > y1:
            continue
        dx = x1-x0
        dy = y1-y0
        if (x0-dy,y0+dx) in trees and (x1-dy,y1+dx) in trees:
            num += 1
    return num

def main():
    lines = sys.stdin.read().strip().splitlines()
    rows = [[i for i,ch in enumerate(line) if ch=='#'] for line in lines]
    trees = {(x,y) for y,row in enumerate(rows) for x in row}
    print(count_squares(rows, trees))
    print(count_tilted_squares(trees))

if __name__ == '__main__':
    main()
