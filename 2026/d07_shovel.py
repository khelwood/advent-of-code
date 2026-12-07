#!/usr/bin/env python3

import sys
import re

from typing import NamedTuple

IS_AT = re.compile(r'(\w+) is at (\d+),(\d+)')
IS_FROM = re.compile(r'(\w+) is \+?(-?\d+),\+?(-?\d+) from (\w+)')
IS_BETWEEN = re.compile(r'(\w+) is between (\w+) and (\w+)')

class Offset(NamedTuple):
    target: str
    source: str
    offset: tuple[int,int]

class Between(NamedTuple):
    middle: str
    first: str
    second: str

def parse_line(line, positions, relations):
    if m := re.fullmatch(IS_AT, line):
        name = m.group(1)
        pos = tuple(int(m.group(i)) for i in (2,3))
        positions[name] = pos
    elif m := re.fullmatch(IS_FROM, line):
        name = m.group(1)
        offset = tuple(int(m.group(i)) for i in (2,3))
        other = m.group(4)
        relations.append(Offset(name, other, offset))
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

def subp(a,b):
    ax,ay = a
    bx,by = b
    return (ax-bx, ay-by)

def addp(a,b):
    ax,ay = a
    bx,by = b
    return (ax+bx, ay+by)

def midp(a,b):
    ax,ay = a
    bx,by = b
    return ((ax+bx)//2, (ay+by)//2)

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
                    entries[r.target] = addp(sc, r.offset)
                elif sc is None:
                    entries[r.source] = subp(tg, r.offset)
        else:
            a = entries.get(r.first)
            b = entries.get(r.middle)
            c = entries.get(r.second)
            if (a is None) + (b is None) + (c is None) >= 2:
                keep.append(r)
            else:
                if a is None:
                    entries[r.first] = addp(b,subp(b,c))
                elif b is None:
                    entries[r.middle] = midp(a,c)
                elif c is None:
                    entries[r.second] = addp(b,subp(b,a))
    relations[:] = keep
    return len(entries) > num_known

def main():
    entries, relations = read_input()
    while refine(entries, relations):
        pass
    print('%s,%s'%entries['SHOVEL'])

if __name__ == '__main__':
    main()
