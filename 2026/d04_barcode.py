#!/usr/bin/env python3

import sys
from itertools import zip_longest

def division_valid(division):
    for chars in zip_longest(*division, fillvalue='?'):
        found = None
        for ch in chars:
            if ch != '?':
                if found is None:
                    found = ch
                elif ch != found:
                    return False
    return True

def print_cost(barcode):
    lb = len(barcode)
    for dl in range(1, lb):
        parts = [barcode[i:i+dl] for i in range(0,lb,dl)]
        if division_valid(parts):
            return dl
    return lb

def main():
    barcodes = sys.stdin.read().strip().splitlines()
    print(sum(map(print_cost, barcodes)))
    long_barcode = ''.join(barcodes)
    print(print_cost(long_barcode))


if __name__ == '__main__':
    main()
