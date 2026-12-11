#!/usr/bin/env python3

import sys
from enum import Enum

State = Enum('State', [('IN_PROGRESS',0), ('SUCCESS',1), ('FAIL',2)])

class Board:
    def __init__(self, grid, wid, hei):
        self.grid = grid
        self.wid = wid
        self.hei = hei

    def __iter__(self):
        xran = range(self.wid)
        return (complex(x,y) for y in range(self.hei) for x in xran)

    def iter_from(self, p):
        xran = range(self.wid)
        if p is None:
            yield from (complex(x,y) for y in range(self.hei) for x in xran)
        px = int(p.real)
        py = int(p.imag)
        yield from (complex(x,py) for x in range(px+1, self.wid))
        yield from (complex(x,y) for y in range(py+1, self.hei) for x in xran)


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

    def count_contents(self):
        num_paths = 0
        num_wild = 0
        for v in self.grid.values():
            if v==WILD:
                num_wild += 1
            elif v != BLOCK:
                num_paths += 1
        return num_paths, num_wild

    def find_start(self, exclude):
        return next((p for p in self if p not in exclude and self.grid[p] in TILES), None)

    def find_state(self):
        if not self.check_tiles():
            return State.FAIL
        used = set()
        num_paths, num_wild = self.count_contents()
        #print(f'num_paths, num_wild={num_paths},{num_wild}')
        grid = self.grid
        for p in self:
            if p not in used and grid[p] in TILES:
                cycle,route = self.follow(p)
                #print(f'cycle,route={cycle,route}')
                if len(route)==num_paths:
                    return State.SUCCESS
                if cycle:
                    return State.FAIL
                used.update(route)
        return State.IN_PROGRESS


    def follow(self, p):
        seen = {p}
        ways = TILES.get(self.grid[p])
        if not ways:
            return {p}
        cycle = False
        for way in ways:
            n = p + way
            newways = TILES.get(self.grid[n])
            while newways:
                seen.add(n)
                way = next(di for di in newways if di != -way)
                n += way
                if n in seen:
                    cycle = True
                    break
                newways = TILES.get(self.grid[n])
            if cycle:
                break
        return cycle,seen

    def possibilities(self, p):
        req, pos = self.find_ways_out(p)
        combined = req|pos
        return (t for t,ds in TILES.items() if req <= ds and ds <= combined)

    def check_tiles(self, vv=False):
        grid = self.grid
        for p,v in grid.items():
            if v in TILES:
                for d in TILES[v]:
                    nv = grid[p+d]
                    if nv in TILES and (-d) not in TILES[nv]:
                        return False
        return True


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

def find_pos_for_guess(board, last_guess=None):
    grid = board.grid
    return next((p for p in board.iter_from(last_guess) if grid[p]==WILD), None)

def solve(board,recent_guess=None,depth=0, verbose=False):
    while improve_board(board):
        pass
    st = board.find_state()
    if st==State.SUCCESS:
        return board
    if st==State.FAIL:
        return None
    p = find_pos_for_guess(board, recent_guess)
    if p is None:
        return None
    saved_grid = dict(board.grid)
    if verbose:
        print(f"{' '*depth}(considering {p})")
    for pos in board.possibilities(p):
        if verbose:
            print(f"{' '*depth}({pos})")
        board.grid[p] = pos
        b = solve(board, p, depth+1, verbose=verbose)
        if b:
            return b
        board.grid = dict(saved_grid)
    if verbose:
        print(f"{' '*depth}(no)")
    return None


def main():
    board = read_board()
    while improve_board(board):
        pass
    print(cost(board))
    print("working...")
    print(bool(solve(board)))
    print(board.find_state())
    print(board.check_tiles())
    print(cost(board))


if __name__ == '__main__':
    main()
