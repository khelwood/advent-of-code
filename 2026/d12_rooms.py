#!/usr/bin/env python3

import sys
import re
import itertools

inf=float('inf')

class Routes:
    def __init__(self):
        self._data = {}
    def __setitem__(self, k, d):
        p1,p2 = k
        if p1==p2:
            return
        data = self._data
        v1 = data.get(p1)
        if v1 is None:
            data[p1] = {p2:d}
        else:
            v1[p2] = d
        v2 = data.get(p2)
        if v2 is None:
            data[p2] = {p1:d}
        else:
            v2[p1] = d
    def __getitem__(self, k):
        if isinstance(k, complex):
            return self._data[k]
        p1,p2 = k
        return self._data[p1][p2]
    def __delitem__(self, p):
        data = self._data
        neighbours = data.pop(p)
        if neighbours:
            for n in neighbours:
                del data[n][p]
    def get(self, p1,p2, default=None):
        data1 = self._data.get(p1)
        if data1 is None:
            return default
        return data1.get(p2, default)
    def update(self, p1,p2, dist):
        if p1==p2:
            return False
        data = self._data
        p1r = data.get(p1)
        if p1r is not None:
            if p1r.get(p2, dist+1) <= dist:
                return False
            p1r[p2] = dist
        else:
            data[p1] = {p2:dist}
        p2r = data.get(p2)
        if p2r is None:
            data[p2] = {p1:dist}
        else:
            p2r[p1] = dist
        return True
    def items(self):
        return self._data.items()
    def __iter__(self):
        return iter(self._data)
    def __len__(self):
        return len(self._data)
    def list(self):
        seen = set()
        contents = []
        for a,ar in self.items():
            for b,d in ar.items():
                if (a,b) in seen:
                    continue
                seen.add((b,a))
                contents.append((a,b,d))
        return contents

class Room:
    def __init__(self, rec, mun):
        self.rec = rec
        self.mun = mun

    def draw(self):
        draw_grid(self.rec, WID, HEI)
        print()
        draw_grid(self.mun, WID, HEI)

def draw_grid(grid,w,h):
    xran = range(w)
    for y in range(h):
        print(''.join(grid[complex(x,y)] for x in xran))

def neighbours(p):
    return (p+1, p-1, p+1j, p-1j)

def read_room_name(ptn=re.compile(r'Room "(\w+)":', flags=re.I)):
    for line in map(str.strip, sys.stdin):
        if line:
            m = re.fullmatch(ptn, line)
            assert m
            return m.group(1)
    return None

def read_grid():
    lines = map(str.strip, sys.stdin)
    grid = {}
    for line in lines:
        if line:
            break
    wid = len(line)
    y = 0
    while line:
        for x,ch in enumerate(line):
            grid[complex(x,y)] = ch
        y += 1
        line = next(lines, None)
    return grid,wid,y

def read_rooms():
    global WID,HEI
    rooms = {}
    while (name := read_room_name()):
        rec, w, h = read_grid()
        mun, _, _ = read_grid()
        rooms[name] = Room(rec, mun)
    WID = w
    HEI = h
    return rooms

def edge(w=None,h=None):
    if w is None:
        w = WID
    if h is None:
        h = HEI
    yield from (complex(0,y) for y in range(h-1))
    yield from (complex(x,h-1) for x in range(w-1))
    yield from (complex(w-1,y) for y in range(h-1,0,-1))
    yield from (complex(x,0) for x in range(w-1,0,-1))

def score_grid(grid, start):
    scores = {start:0}
    new = {start}
    score = 0
    while new:
        score += 1
        cur = new
        new = set()
        for p in cur:
            for n in neighbours(p):
                if n not in scores and grid.get(n)=='.':
                    scores[n] = score
                    new.add(n)
    return scores

def bump_out(p1,p2,dist, wid, hei):
    if p1.real==wid-1:
        p1 += 1
        dist += 1
    elif p1.imag==hei-1:
        p1 += 1j
        dist += 1
    if p2.real==wid-1:
        p2 += 1
        dist += 1
    elif p2.imag==hei-1:
        p2 += 1j
        dist += 1
    return p1,p2,dist

def find_mundane_routes(grid, doors):
    # I add one step to the routes that end at the right or bottom edge
    #  to make them coincide with the left or top edge of the adjacent tile
    routes = Routes()
    ld = len(doors)
    for i in range(ld-1):
        door1 = doors[i]
        scores = score_grid(grid, door1)
        for j in range(i+1, ld):
            door2 = doors[j]
            sc = scores.get(door2, inf)
            if sc != inf:
                p1,p2,dist = bump_out(door1,door2,sc, WID,HEI)
                routes[p1,p2] = dist
    return routes

def prune_interior(routes, wid, hei):
    # Any interior point with only one route is a dead end (delete it)
    # Any interior point with just two routes might as well be replaced
    #  by one combined route between its two neighbours
    interior = {p for p in routes if (0 != p.real != wid and 0 != p.imag != hei)}
    found = True
    while found:
        found = False
        for p in list(interior):
            nbrs = routes[p]
            if len(nbrs) <= 1:
                del routes[p]
                interior.remove(p)
                changed = True
            elif len(nbrs) == 2:
                (p1, d1), (p2, d2) = nbrs.items()
                del routes[p]
                routes.update(p1,p2,d1+d2)
                interior.remove(p)
                changed = True

def combine_routes(routes, wid, hei):
    outer = [p for p in routes if not (0 != p.real != wid and 0 != p.imag != hei)]
    found = True
    while found:
        found = False
        for start in outer:
            rs = routes[start]
            for dest in list(rs):
                if dest==start:
                    continue
                d = rs[dest]
                for end,dn in routes[dest].items():
                    if start != end != dest and routes.update(start, end, d + dn):
                        found = True

def outer_routes(routes, wid, hei):
    doors = {p for p in routes if not (0 != p.real != wid and 0 != p.imag != hei)}
    outer_routes = Routes()
    for p1,p2 in itertools.combinations(doors, 2):
        d = routes.get(p1,p2)
        if d is not None:
            outer_routes[p1,p2] = d
    return outer_routes

def find_rec_routes(room, rooms, depth):
    # find routes in the room using the routes at depth-1 already found
    combined_routes = Routes()
    TILE_WID = WID**depth
    TILE_HEI = HEI**depth
    TILE_HEI_J = TILE_HEI*1j
    WHOLE_WID = TILE_WID*WID
    WHOLE_HEI = TILE_HEI*HEI
    for cp,cname in room.rec.items():
        offset = TILE_WID*cp.real + TILE_HEI_J*cp.imag
        cell = rooms[cname]
        for p1,p2,d in cell.routes[depth-1].list():
            combined_routes.update(p1+offset, p2+offset, d)
    prune_interior(combined_routes, WHOLE_WID, WHOLE_HEI)
    combine_routes(combined_routes, WHOLE_WID, WHOLE_HEI)
    return outer_routes(combined_routes, WHOLE_WID, WHOLE_HEI)

def find_cross_distance(room, depth):
    WHOLE_WID = WID**(depth+1)
    routes = room.routes[depth]
    best = inf
    for pl,plroutes in routes.items():
        if pl.real==0:
            for pr, dist in plroutes.items():
                if pr.real==WHOLE_WID and dist < best:
                    best = dist
    return best-1 # subtract one to counteract bump_out

def main():
    rooms = read_rooms()
    for name,room in rooms.items():
        room.doors = doors = [p for p in edge() if room.mun[p]=='.']
        room.routes = [find_mundane_routes(room.mun, doors)]
        #room.draw()
    print("...", end=' ', flush=True)
    for depth in range(9):
        for room in rooms.values():
            routes = find_rec_routes(room, rooms, depth+1)
            room.routes.append(routes)
    print("routes calculated")
    print(find_cross_distance(rooms["T"], 9))


if __name__ == '__main__':
    main()
