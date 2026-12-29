# .venv\Scripts\python approve.py 1
# .venv\Scripts\python approve.py 2
# .venv\Scripts\python approve.py 3


import json
import sys
from pathlib import Path

LIVE_FILE = Path("live.json")  # remembers which version the bank is using


def read_report(version):
    return json.loads(Path(f"models/v{version}/report.json").read_text())


def approve(version):
    new = read_report(version)

    # 1. If a model is already live, the new one must be cheaper
    if LIVE_FILE.exists():
        live_version = json.loads(LIVE_FILE.read_text())["version"]
        live = read_report(live_version)
        print(f"Live: v{live_version} costs RM{live['cost']:,}")
        print(f"New:  v{version} costs RM{new['cost']:,}")
        if new["cost"] >= live["cost"]:
            print(f"REJECTED. Keep using v{live_version}")
            return False

    # 2. Remember the versions used before, then make the new model live
    history = []
    if LIVE_FILE.exists():
        old = json.loads(LIVE_FILE.read_text())
        history = old.get("history", []) + [old["version"]]
    LIVE_FILE.write_text(json.dumps({"version": version, "history": history}))
    print(f"APPROVED. v{version} is now live")
    return True


if __name__ == "__main__":
    approve(int(sys.argv[1]))  # the number you type after approve.py
