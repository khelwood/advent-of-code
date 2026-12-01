#!/usr/bin/env python3

import sys
import operator
from collections import Counter
from functools import reduce

def read_ids():
    return map(int, filter(bool, sys.stdin.read().splitlines()))

def main():
    c = Counter(read_ids())
    ids = sorted(c, key=c.get)
    print(reduce(operator.mul, ids[-3:]))
    print(reduce(operator.mul, ids[:3]))

if __name__ == '__main__':
    main()
