#!/usr/bin/env python3
"""Resolve pytm threats and export a CSV."""
import csv
from collections import Counter
import tm_medledger as m

m.tm.check()
m.tm.resolve()
findings = m.tm.findings

def target(f):
    t = getattr(f, 'target', None)
    if t:
        return str(t)
    el = getattr(f, 'element', None)
    return getattr(el, 'name', '?')

print(f'Total findings: {len(findings)}')
for sev, n in Counter(str(getattr(f, 'severity', 'n/a')) for f in findings).most_common():
    print(f'  {sev:<15} {n}')

with open('../reports/threats.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['threat_id', 'severity', 'target', 'description'])
    for f in findings:
        w.writerow([
            getattr(f, 'threat_id', ''),
            getattr(f, 'severity', ''),
            target(f),
            getattr(f, 'description', '')
        ])
print('Wrote ../reports/threats.csv')
