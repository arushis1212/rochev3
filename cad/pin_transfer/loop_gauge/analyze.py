"""Summarize actual two-pin observations without extrapolating cycle reliability."""
from pathlib import Path
import argparse
import csv
import json
import math


def summarize(records):
    groups={}
    ids=set()
    for line,row in enumerate(records,2):
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f'Incorrect number of cells in row {line}')
        if not all(row[k].strip() for k in ('setup_id','trial_id','yarn_lot','hook')):
            raise ValueError(f'Missing specimen or setup in row {line}')
        if row['trial_id'] in ids:
            raise ValueError(f'Duplicate trial ID in row {line}')
        ids.add(row['trial_id'])
        if row['mode'] not in ('loop','stitch'):
            raise ValueError(f'Unknown trial mode in row {line}')
        def measure(key,positive=True):
            x=float(row[key])
            if not math.isfinite(x) or x<0 or (positive and not x):
                raise ValueError(f'Invalid measurement in row {line}, column {key}')
            return x
        def observed(key):
            if row[key] not in ('yes','no'):
                raise ValueError(f'Expected yes or no in row {line}, column {key}')
            return int(row[key]=='yes')
        d1,d2=measure('pin1_d_mm'),measure('pin2_d_mm')
        span=[measure(k+'_outside_mm') for k in ('entry','first','spread')]
        if min(span)<d1+d2:raise ValueError(f'Overlapping metal pins in row {line}')
        err=2*measure('span_uncertainty_mm')
        m=max(measure('mark1_shift_mm',False),measure('mark2_shift_mm',False))
        delta=span[2]-span[0]
        key=(row['setup_id'],row['mode'])
        settings=dict(yarn_lot=row['yarn_lot'],hook=row['hook'],diameters_mm=[d1,d2])
        group=groups.setdefault(key,dict(setup_id=key[0],mode=key[1],settings=settings,
                                         trials=[],held_both=0,snag=0,manual_correction=0,retrieved=0))
        if group['settings']!=settings:raise ValueError(f'Mixed setup in row {line}')
        for k in ('held_both','snag','manual_correction','retrieved'):
            group[k]+=observed(k)
        group['trials'].append(dict(id=row['trial_id'],centers_mm=[a-(d1+d2)/2 for a in span],
            spread_change_interval_mm=[delta-err,delta+err],increase_resolved=delta>err,
            max_observed_mark_shift_mm=m))
    if not groups:raise ValueError('No trials recorded. Enter bench measurements first.')
    return list(groups.values())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('csv_file',type=Path)
    with parser.parse_args().csv_file.open(encoding='utf-8-sig',newline='') as src:
        print(json.dumps(summarize(csv.DictReader(src)),indent=2))
