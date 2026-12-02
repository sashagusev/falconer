#!/usr/bin/env python3
'''The rg summary table must print numbers as ldsc.py does.

ldsc.py prints the table with pandas (0.20 in its Python 2.7 environment) at
display.precision 4: a column holding a value below 1e-4 is printed in scientific
notation as a whole (this is what keeps small p-values), other columns with four
decimals, columns holding 'NA' with four significant digits.  rg_table_pandas020.json
holds tables and the text pandas 0.20.3 produced for them; the comparison is by
whitespace-separated field (the column alignment of that pandas version is not copied).

    python3 ldsc/tests/test_rg_table.py
'''
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from fastldsc.sumstats import _format_table  # noqa: E402


def frame(case):
    x = pd.DataFrame()
    for c in case['cols']:
        v = list(case['data'][c])
        if c not in ('p1', 'p2'):
            v = [float(a) for a in v]
            if case['na'] == [-1]:          # 'NA' in some columns of one row
                if c in ('unit', 'z', 'psmall', 'big'):
                    v[0] = 'NA'
            else:                           # 'NA' in every numeric column of the listed rows
                for i in case['na']:
                    v[i] = 'NA'
        x[c] = v
    return x


def main():
    cases = json.load(open(os.path.join(HERE, 'rg_table_pandas020.json')))
    bad = n = 0
    for k, case in enumerate(cases):
        got = [ln.split() for ln in _format_table(frame(case)).split('\n')]
        want = [ln.split() for ln in case['expected'].split('\n')]
        n += sum(len(w) for w in want)
        if got != want:
            bad += 1
            print('table %d differs' % k)
            for g, w in zip(got, want):
                for a, b in zip(g, w):
                    if a != b:
                        print('   ours %s   pandas 0.20.3 %s' % (a, b))
    print('%d tables, %d fields: %s' % (len(cases), n, 'FAILED' if bad else 'all identical'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
