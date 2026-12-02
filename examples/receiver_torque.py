"""Find the common closing torque for the marked-yarn receiver load cases."""
import csv
from pathlib import Path


def feasible_torque():
    folder = Path(__file__).resolve().parents[1]/'cad'/'receiver_wrist'/'spring_bias'
    with (folder/'torque_ranges.csv').open() as f:
        rows = list(csv.DictReader(f))
    return (max(float(row['minimum_Nmm']) for row in rows),
            min(float(row['maximum_Nmm']) for row in rows))


if __name__=='__main__':
    lower,upper=feasible_torque()
    print(f"Common closing torque {lower:.9f} to {upper:.9f} N·mm")
