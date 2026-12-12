#!/usr/bin/env python3

import sys
import re

from typing import NamedTuple

CLAUSE_PTN = re.compile(r'acc ([<>]) (-?\d+)'.replace(' ',r'\s*'))

class Statement(NamedTuple):
    acc_minus: bool
    addend: int
    comp:str|None
    limit:int|None

    def __call__(self, acc):
        comp = self.comp
        if comp is not None:
            if (acc >= self.limit) if comp=='<' else (acc <= self.limit):
                return acc
        return (-acc if self.acc_minus else acc) + self.addend

    def adapt_interval(self, lower, upper, count):
        addend = self.addend
        if self.acc_minus:
            nl = addend - upper
            nu = addend - lower
        else:
            nl = addend + lower
            nu = addend + upper
        return (nl,nu,count)

    def apply_to_interval(self, lower, upper, count):
        comp = self.comp
        if comp is None:
            yield self.adapt_interval(lower, upper, count)
            return
        limit = self.limit
        if comp=='<':
            if upper < limit:
                yield self.adapt_interval(lower, upper, count)
            elif lower >= limit:
                yield (lower, upper, count)
            else:
                yield self.adapt_interval(lower, limit-1, count)
                yield (limit, upper, count)
        else:
            if lower > limit:
                yield self.adapt_interval(lower, upper, count)
            elif upper <= limit:
                yield (lower, upper, count)
            else:
                yield (lower, limit, count)
                yield self.adapt_interval(limit+1, upper, count)

    @classmethod
    def parse(cls, line):
        expr,_,clause = line.partition(' if ')
        assert expr.startswith('acc = ')
        expr = expr[6:]
        if expr.startswith('acc + '):
            addend = int(expr[6:])
            acc_minus = False
        else:
            assert expr.endswith(' - acc')
            addend = int(expr[:-6])
            acc_minus = True
        if clause:
            m = CLAUSE_PTN.fullmatch(clause)
            if not m:
                raise ValueError(line)
            op,lim = m.groups()
            lim = int(lim)
        else:
            op = lim = None
        return cls(acc_minus,addend,op,lim)

def read_input():
    return [Statement.parse(line) for line in filter(bool, map(str.strip, sys.stdin))]

def execute(statements, acc):
    for st in statements:
        acc = st(acc)
    return acc

def combine_itervals(inte1, inte2):
    if inte2 < inte1:
        inte1,inte2 = inte2,inte1
    pl,pu,pc = inte1
    l,u,c = inte2
    if pl==l and pu==u:
        return [(pl,pu,c+pc)] #full overlap
    if pl==l:
        assert pu < u
        return [(pl,pu,c+pc), (pu+1,u,c)]
    assert pl < l
    if l==pu and c==pc:
        return [(pl,u,c)] #perfect join
    if l >= pu: # disjoint
        return None # signal no change
    if u==pu:
        return [(pl,l-1,pc),(l,u,pc+c)]
    if u < pu: # fully contained
        return [(pl,l-1,pc), (l,u,pc+c), (u+1,pu,pc)]
    # venn overlap
    return [(pl, l-1, pc), (l,pu,pc+c), (pu+1,u,c)]

def sanitise_intervals(intervals):
    intervals.sort()
    any_change = True
    while any_change:
        any_change = False
        i = 0
        while i + 1 < len(intervals):
            inte1 = intervals[i]
            inte2 = intervals[i+1]
            combined = combine_itervals(inte1, inte2)
            if combined is None:
                i += 1
            else:
                intervals[i:i+2] = combined
                if len(combined) > 1:
                    i += len(combined)-1
                any_change = True
    return intervals

def execute_interval(statements, interval):
    intervals = [interval]
    for i,st in enumerate(statements):
        # print("STATEMENT", i)
        new_intervals = []
        for inte in intervals:
            new_intervals.extend(st.apply_to_interval(*inte))
        # print(new_intervals)
        intervals = sanitise_intervals(new_intervals)
        # print(intervals)
    return intervals

def count_hits(intervals, target):
    return sum(c for (l,u,c) in intervals if l <= target <= u)

def main():
    statements = read_input()
    print(execute(statements, 2026))
    #print(len(reverse_execute(statements, 2026)))
    #print(execute_interval(statements, (2026,2026,1)))
    inf = float('inf')
    intervals = execute_interval(statements, (-inf,inf,1))
    print(count_hits(intervals, 2026))

    # NB 31415926 -> 2026
    #    31415926535897 -> 2026
    # some digits of pi lead to the target 2026


if __name__ == '__main__':
    main()
