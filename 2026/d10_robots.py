#!/usr/bin/env python3

import sys

class Maze:
    def __init__(self, grid, wid, hei):
        self.grid = grid
        self.wid = wid
        self.hei = hei
        self.shelters = {p for p,v in grid.items() if v=='S'}
        self.robots = {p for p,v in grid.items() if v=='@'}
    def step(self, p, d):
        n = p+d
        v = self.grid[n]
        return p if v=='#' else n

DIRS = (-1,1,-1j,1j)

def read_mazes():
    mazes = []
    grid = {}
    y = 0
    for line in map(str.strip, sys.stdin):
        if not line:
            if grid:
                mazes.append(Maze(grid, wid, y))
                grid = {}
            y = 0
        else:
            wid = len(line)
            for x,ch in enumerate(line):
                grid[complex(x,y)] = ch
            y += 1
    if grid:
        mazes.append(Maze(grid, wid, y))
    return mazes

def score_maze(maze):
    scores = {}
    cur = set()
    grid = maze.grid
    wid = maze.wid
    hei = maze.hei
    cur = maze.shelters
    for p in cur:
        scores[p] = 0
    score = 0
    while cur:
        score += 1
        last = cur
        cur = set()
        for p in last:
            for d in DIRS:
                n = p+d
                v = grid.get(n)
                if v and v in '@.' and n not in scores:
                    cur.add(n)
                    scores[n] = score
    return scores

def draw_maze(maze):
    draw_grid(maze.grid, maze.wid, maze.hei)

def draw_grid(grid, wid, hei):
    print(f"wid={wid}, hei={hei}")
    for y in range(hei):
        print(''.join(grid[complex(x,y)] for x in range(wid)))

def in_shelter(maze, state):
    grid = maze.grid
    return all(grid[p]=='S' for p in state)

def filter_states(maze, new_states, limit):
    scores = maze.scores
    return [st for st in new_states if all(scores[p] <= limit for p in st)]

def broadcast_steps(maze, verbose=False, _dirs=DIRS):
    # For pragmatic reasons, when we get too many states, we just
    # start filtering out the ones that are not close to finishing
    grid = maze.grid
    robots = tuple(maze.robots)
    enable_filtering = (len(robots) > 4)
    all_states = set()
    new_states = {robots}
    all_states = set(robots)
    steps = 0
    steps_limit = None
    while new_states:
        if enable_filtering and not steps_limit and len(new_states) > 200_000:
            steps_limit = steps+10
        if steps_limit:
            if verbose:
                print(f"filtering {len(new_states)} states down to ", end='')
            new_states = filter_states(maze, new_states, steps_limit-steps)
            if verbose:
                print(len(new_states))
        old_states = new_states
        new_states = set()
        steps += 1
        if verbose:
            print(f'(steps: {steps}, states: {len(old_states)})')
        for state in old_states:
            for d in _dirs:
                new_state = tuple(maze.step(p,d) for p in state)
                if new_state not in all_states:
                    if in_shelter(maze, new_state):
                        return steps
                    new_states.add(new_state)
                    all_states.add(new_state)
    return None

def main():
    mazes = read_mazes()
    for maze in mazes:
        maze.scores = score_maze(maze)
    result = 1
    for maze in mazes:
        moves = 0
        for k,v in maze.grid.items():
            if v == '@':
                moves += maze.scores[k]
        result *= moves
    print(result)
    result = 1
    for maze in mazes:
        bc = broadcast_steps(maze)
        print('broadcast steps:', bc)
        result *= bc
    print(result)



if __name__ == '__main__':
    main()
