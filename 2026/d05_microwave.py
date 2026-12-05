#!/usr/bin/env python3

import sys
import re

from functools import partial
from itertools import product

BUTTON_FUNCS = []

def button(ptn):
    ptn = re.compile(r'\[' + ptn.replace('#',r'(\d)') + ']')
    def inner_func(func):
        func.pattern = ptn
        BUTTON_FUNCS.append(func)
        return func
    return inner_func

@button('#')
def appendnum(num, value):
    return value*10 + num

@button(r'\*#')
def multnum(num, value):
    return value*num

@button('/#')
def divnum(num, value):
    return value//num

@button('#->#')
def replacenum(a,b, value):
    return int(str(value).replace(str(a),str(b)))

@button('oct')
def octnum(value):
    return int(oct(value)[2:])

@button('bksp')
def bksp(value):
    return value//10

def parse_button(string):
    for func in BUTTON_FUNCS:
        m = re.fullmatch(func.pattern, string)
        if m:
            groups = m.groups()
            return partial(func, *[int(n) for n in groups]) if groups else func
    raise ValueError(repr(string))

def read_buttons():
    return [parse_button(line) for line in sys.stdin.read().strip().split()]

def main():
    buttons = read_buttons()
    found = set()
    for presses in range(4):
        for seq in product(buttons, repeat=presses):
            value = 0
            for button in buttons:
                value = button(value)
            found.add(value)
    print(sum(found))
    found = set()
    newfound = {0}
    while newfound:
        found |= newfound
        last = newfound
        newfound = set()
        for num in last:
            for button in buttons:
                new = button(num)
                if new <= 9999 and new not in found:
                    newfound.add(new)
    print(sum(found))

if __name__ == '__main__':
    main()
