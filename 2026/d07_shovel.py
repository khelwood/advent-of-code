#!/usr/bin/env python3

import sys
import re
import z3

from typing import NamedTuple

IS_AT = re.compile(r'(\w+) is at (\d+),(\d+)')
IS_FROM = re.compile(r'(\w+) is \+?(-?\d+),\+?(-?\d+) from (\w+)')
IS_BETWEEN = re.compile(r'(\w+) is between (\w+) and (\w+)')

class Offset(NamedTuple):
    target: str
    source: str
    offset: complex

class Between(NamedTuple):
    middle: str
    first: str
    second: str

def parse_line(line, positions, relations):
    if m := re.fullmatch(IS_AT, line):
        name = m.group(1)
        x,y = (int(m.group(i)) for i in (2,3))
        positions[name] = complex(x,y)
    elif m := re.fullmatch(IS_FROM, line):
        name = m.group(1)
        x,y = (int(m.group(i)) for i in (2,3))
        other = m.group(4)
        relations.append(Offset(name, other, complex(x,y)))
    elif m := re.fullmatch(IS_BETWEEN, line):
        name = m.group(1)
        first,second = map(m.group, (2,3))
        relations.append(Between(name, first, second))
    else:
        raise ValueError(repr(line))

def read_input():
    entries = {}
    relations = []
    for line in filter(bool, map(str.strip, sys.stdin)):
        parse_line(line, entries, relations)
    return entries, relations

def refine(entries, relations):
    keep = []
    num_known = len(entries)
    for r in relations:
        if isinstance(r, Offset):
            tg = entries.get(r.target)
            sc = entries.get(r.source)
            if tg is None and sc is None:
                keep.append(r)
            else:
                if tg is None:
                    entries[r.target] = sc + r.offset
                elif sc is None:
                    entries[r.source] = tg - r.offset
        else:
            a = entries.get(r.first)
            b = entries.get(r.middle)
            c = entries.get(r.second)
            if (a is None) + (b is None) + (c is None) >= 2:
                keep.append(r)
            else:
                if a is None:
                    entries[r.first] = b + b - c
                elif b is None:
                    entries[r.middle] = (a+c)/2
                elif c is None:
                    entries[r.second] = b + b - a
    relations[:] = keep
    return len(entries) > num_known

def solve(entries, relations):
    def var(name, _cache={}):
        v = _cache.get(name)
        if v is None:
            v = _cache[name] = z3.Complex(name)
        return v
    sol = z3.Solver()
    for k,v in entries.items():
        sol.add(var(k)==v)
    for r in relations:
        if isinstance(r, Offset):
            src = var(r.source)
            tgt = var(r.target)
            sol.add(src+r.offset==tgt)
        else:
            a,b,c = map(var, (r.first, r.middle, r.second))
            sol.add(a+c==b+b)
    assert sol.check()==z3.sat
    return sol.model()

def main():
    entries, relations = read_input()
    while refine(entries, relations):
        pass
    shovel = entries['SHOVEL']
    print('%d,%d'%(shovel.real, shovel.imag))
    model = solve(entries, relations)
    z = z3.Complex('X')
    zre = model.evaluate(z.real_part()).as_long()
    zim = model.evaluate(z.imag_part()).as_long()
    print('%d,%d'%(zre, zim))

if __name__ == '__main__':
    main()
