# .venv\Scripts\python make_hard_times.py
# .venv\Scripts\python watch.py data/batch_3.csv
# .venv\Scripts\python watch.py data/hard_times.csv

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

COLUMNS = ["LIMIT_BAL", "AGE", "PAY_0", "BILL_AMT1", "PAY_AMT1"]
WARNING = 0.2  # a common limit for a big change


def load_training_data():
    # Find the live model, then load the customers it learned from
    version = json.loads(Path("live.json").read_text())["version"]
    report = json.loads(Path(f"models/v{version}/report.json").read_text())
    print(f"Live model: v{version}")
    tables = [
        pd.read_csv(f"data/batch_{n}.csv") for n in range(1, report["batches"] + 1)
    ]
    return pd.concat(tables)


def drift_score(old, new):
    # 1. Cut the old customers into about 10 equal groups
    edges = np.unique(old.quantile(np.arange(0.1, 1.0, 0.1)))

    # 2. What share of old and new customers falls in each group?
    groups = len(edges) + 1
    old_share = np.bincount(np.digitize(old, edges), minlength=groups) / len(old)
    new_share = np.bincount(np.digitize(new, edges), minlength=groups) / len(new)

    # 3. Add up the differences. 0.001 avoids dividing by zero
    old_share = old_share.clip(0.001)
    new_share = new_share.clip(0.001)
    return float(((new_share - old_share) * np.log(new_share / old_share)).sum())


def watch(new_file):
    old = load_training_data()
    new = pd.read_csv(new_file)
    changed = []
    for column in COLUMNS:
        score = drift_score(old[column], new[column])
        print(f"{column:10} {score:.3f}", "CHANGED" if score >= WARNING else "ok")
        if score >= WARNING:
            changed.append(column)
    print("WARNING: check the model" if changed else "All good")
    return changed


if __name__ == "__main__":
    watch(sys.argv[1])  # the file name you type after watch.py
