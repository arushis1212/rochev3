"""Compare two nodal forces per edge with the native solid calculation at each saved pose."""
import json
import math
from pathlib import Path


def compare():
    data = json.loads(Path(__file__).with_name('stripper.json').read_text())
    rows = data['poses']
    cases = {(row['time_us'],row['edge']) for row in rows}
    times = {t for t,edge in cases}
    edges = {edge for t,edge in cases}
    if len(times)!=9 or len(edges)!=3 or len(cases)!=len(rows) or len(cases)!=len(times)*len(edges):
        raise ValueError('Expected nine distinct poses on each of the three contact edges.')
    peak = 0.
    for row in rows:
        for key in ('native_N','integrated_N'):
            pair = row[key]
            if len(pair)!=2 or any(len(v)!=3 or not all(map(math.isfinite,v)) for v in pair):
                raise ValueError('Each element needs two finite three-dimensional load vectors.')
        for native,integrated in zip(row['native_N'],row['integrated_N']):
            peak = max(peak,math.dist(native,integrated))
    if peak > 1e-10:
        raise ValueError('Edge pressure and native loads differ beyond the replay tolerance.')
    return peak


if __name__=='__main__':
    print(f'Largest nodal force difference across nine poses: {compare():.6g} N')
