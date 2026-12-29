#  del live.json
#  .venv\Scripts\python approve.py 1
# .venv\Scripts\python approve.py 2
# .venv\Scripts\python rollback.py

import json
from pathlib import Path

LIVE_FILE = Path("live.json")


def rollback():
    # 1. See which version is live, and which ones came before it
    live = json.loads(LIVE_FILE.read_text())
    history = live.get(
        "history", []
    )  # means "give me the history, or an empty list if there isn't one".
    if not history:
        print(f"No older version to go back to. Keep using v{live['version']}")
        return False

    # 2. Take the most recent older version and make it live again
    previous = history.pop()  # takes the last item off the list and gives it to you.
    LIVE_FILE.write_text(json.dumps({"version": previous, "history": history}))
    print(f"ROLLED BACK from v{live['version']} to v{previous}")
    return True


if __name__ == "__main__":
    rollback()
