"""
Remove-Item -Recurse models
del live.json
mkdir new_customers
move data\batch_3.csv new_customers
.venv\Scripts\python train.py 1
.venv\Scripts\python approve.py 1
.venv\Scripts\python train.py 2
.venv\Scripts\python approve.py 2
.venv\Scripts\python pipeline.py

# check results on live result: "{"version": 2, "history": [1]}"
type live.json
dir new_customers

"""

import json
from pathlib import Path

from approve import approve
from train import train
from watch import watch

# 1. How many batches do we have, and how many has a model already seen?
batches = len(list(Path("data").glob("batch_*.csv")))
reports = [
    json.loads(path.read_text()) for path in Path("models").glob("v*/report.json")
]
seen = max([report["batches"] for report in reports], default=0)

if batches <= seen:
    print("No new customers. Nothing to do")
else:
    # 2. Compare the newest customers with the ones the live model learned from
    if Path("live.json").exists():
        watch(f"data/batch_{batches}.csv")

    # 3. Train a new version, then use it only if it is cheaper
    report = train(batches)
    print(report)
    approve(report["version"])
