# .venv\Scripts\python prepare.py
# .venv\Scripts\python train.py 1
# .venv\Scripts\python train.py 2

import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix

# Example costs I assumed. A real bank would use its own numbers
COST_MISSED = 5000  # RM lost for each bad customer not caught
COST_FALSE_ALARM = 500  # RM lost for each false alarm
NOT_USED = ["defaulted", "SEX", "AGE", "MARRIAGE"]  # the answer, and personal details


def train(batches):
    # 1. Join all the batches that have arrived so far
    tables = [pd.read_csv(f"data/batch_{n}.csv") for n in range(1, batches + 1)]
    data = pd.concat(tables)

    # 2. Train the model
    model = RandomForestClassifier(
        n_estimators=200,
        min_samples_leaf=20,
        class_weight="balanced",
        random_state=42,
        n_jobs=2,
    )
    model.fit(data.drop(columns=NOT_USED), data["defaulted"])

    # 3. Work out what its mistakes cost on the test customers
    test = pd.read_csv("data/test.csv")
    guesses = model.predict(test.drop(columns=NOT_USED))
    _, false_alarms, missed, caught = confusion_matrix(
        test["defaulted"], guesses
    ).ravel()
    cost = missed * COST_MISSED + false_alarms * COST_FALSE_ALARM

    # 4. Save the model and its report in a new version folder
    version = len(list(Path("models").glob("v*"))) + 1
    folder = Path(f"models/v{version}")
    folder.mkdir(parents=True)
    joblib.dump(model, folder / "model.joblib")
    report = {
        "version": version,
        "batches": batches,
        "customers": len(data),
        "recall": round(float(caught / (caught + missed)), 3),
        "cost": int(cost),
    }
    (folder / "report.json").write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    batches = int(sys.argv[1])  # the number you type after train.py
    print(train(batches))
