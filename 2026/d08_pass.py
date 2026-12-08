#!/usr/bin/env python3

"""
L is length of seed.
After first L characters, there is a chunk of length 1, then a chunk
of length 2, then a chunk of length 3...

Of the chunked section, after one chunk, length is 1
after 2 chunks, length is 1+2==3
after 3 chunks, length is 1+2+3==6
after N chunks, length is N*(N+1)//2

So. Given position P+L, the character is in chunk N
where N is the smallest that N*(N+2)//2 >= P.
The contents of chunk N depend on the contents of the previous chunk.
"""

import sys
import math

def expect_input(expected):
    line = next(sys.stdin).strip()
    assert line.startswith(expected)
    return line[len(expected):].strip()

def extend(string, step):
    return string + (string[0] if step==0 else string[step+step:step-1:-1])

def create_pwchar(seed):
    # Create a cached function to calculate the character at a position
    cache = {i:ch for (i,ch) in enumerate(seed, 1)}
    LS = len(seed)
    def pwchar(index):
        ch = cache.get(index)
        if ch is None:
            pos = index - LS
            n = math.ceil((-1 + (1 + 8*pos)**0.5)/2)
            pos = n*(n+1)//2 + n - pos
            ch = cache[index] = pwchar(pos)
        return ch
    return pwchar

def main():
    seed = expect_input('Seed:')
    start = int(expect_input('Password start:'))
    length = int(expect_input('Password length:'))
    step = 0
    string = seed
    while len(string) < start + length - 1:
        string = extend(string, step)
        step += 1
    print(string[start-1:start+length-1])
    pwchar = create_pwchar(seed)
    start += 10**14
    print(''.join(pwchar(i) for i in range(start, start+length)))

if __name__ == '__main__':
    main()
