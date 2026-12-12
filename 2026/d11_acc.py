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
        yield (pl,pu,c+pc) #full overlap
        return
    if pl==l:
        assert pu < u
        yield (pl,pu,c+pc)
        yield (pu+1,u,c)
        return
    assert pl < l
    if l==pu and c==pc:
        yield (pl,u,c) #perfect join
        return
    if l >= pu: # disjoint
        yield inte1
        yield inte2
        return
    if u==pu:
        yield (pl,l-1,pc)
        yield (l,u,pc+c)
        return
    if u < pu:
        # fully contained
        yield (pl,l-1,pc)
        yield (l,u,pc+c)
        yield (u+1,pu,pc)
        return
    # venn overlap
    yield (pl, l-1, pc)
    yield (l,pu,pc+c)
    yield (pu+1,u,c)

def disjoint(inte1, inte2):
    if inte2 < inte1:
        inte1, inte2 = inte2, inte1
    pl,pu,pc = inte1
    l,u,c = inte2
    return (l != pl and (l > pu or l==pu and c!=pc))

def adj_pairs(seq):
    if not seq:
        return
    it = iter(seq)
    last = next(it)
    for cur in it:
        yield (last,cur)
        last = cur

def sanitise_intervals(intervals):
    intervals.sort()
    any_change = True
    while any_change:
        any_change = False
        for i in range(len(intervals)-1):
            inte1 = intervals[i]
            inte2 = intervals[i+1]
            if not disjoint(inte1, inte2):
                combined = list(combine_itervals(inte1, inte2))
                intervals[i:i+2] = combined
                # print(f"(sanitising {inte1}, {inte2} to {combined})")
                any_change = True
                break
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
