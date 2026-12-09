#!/usr/bin/env python3

import sys
from typing import NamedTuple

class Board(NamedTuple):
    grid: dict
    wid: int
    hei: int

    def __iter__(self):
        xran = range(self.wid)
        return (complex(x,y) for y in range(self.hei) for x in xran)

    def __contains__(self, p):
        p = complex(p)
        x = p.real
        y = p.imag
        if not (x.is_integer() and y.is_integer()):
            return False
        return (0 <= x < self.wid and 0 <= y < self.hei)

    def find_ways_out(self, p):
        req = set()
        pos = set()
        grid = self.grid
        for d in DIRS:
            ap = p + d
            if ap not in self:
                continue
            av = grid[ap]
            if av==WILD:
                pos.add(d)
            adirs = TILES.get(av)
            if adirs and (-d) in adirs:
                req.add(d)
        return req,pos


UP = -1j
DOWN = 1j
LEFT = -1
RIGHT = 1
DIRS = (UP,DOWN,LEFT,RIGHT)

TILES = {k:frozenset(v) for k,v in [('F', (RIGHT,DOWN)), ('-',(LEFT,RIGHT)),
    ('7',(LEFT,DOWN)), ('L',(UP,RIGHT)), ('|',(UP,DOWN)), ('J',(UP,LEFT))]}
RTILES = {v:k for k,v in TILES.items()}
COSTS = {'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
BLOCK = '#'
WILD = '.'

def read_board():
    grid = {}
    y = 0
    for y,line in enumerate(filter(bool, map(str.strip, sys.stdin))):
        for x,ch in enumerate(line):
            grid[complex(x,y)] = ch
    wid = len(line)
    hei = y+1
    return Board(grid,wid,hei)

def draw_board(board):
    grid = board.grid
    xran = range(board.wid)
    for y in range(board.hei):
        print(''.join(grid[complex(x,y)] for x in xran))

def improve_board(board):
    grid = board.grid
    wid,hei = board.wid, board.hei
    changed = False
    for p in board:
        if grid[p]==WILD:
            req,pos = board.find_ways_out(p)
            if len(req)==2:
                grid[p] = RTILES[frozenset(req)]
                changed = True
            elif len(req) + len(pos)==2:
                grid[p] = RTILES[frozenset(req|pos)]
                changed = True
    return changed

def cost(board):
    xran = range(board.wid)
    grid = board.grid
    total = 0
    for y in range(board.hei):
        for x in xran:
            vcost = COSTS.get(grid[complex(x,y)])
            if vcost:
                total += vcost * (1 + 1000*x + y)
    return total

def main():
    board = read_board()
    while improve_board(board):
        pass
    print(cost(board))

    #draw_board(board)


if __name__ == '__main__':
    main()
