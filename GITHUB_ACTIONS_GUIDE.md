# How to automate retraining with GitHub Actions

Dec 29, 2026 · @john

GitHub Actions runs your code on GitHub’s computers when something happens in your repository. In [credit-risk-platform](https://github.com/chungfung0816/credit-risk-platform), pushing a new customer file makes GitHub train a new model, compare it with the live one, and save the result.

## The idea in two uploads

|  | First upload | Second upload |
| --- | --- | --- |
| What you push | The whole project, with batches 1 and 2 | Only `data/batch_3.csv` |
| Does it start a run? | Yes, because batch files are included | Yes, because a new batch file is included |
| Batches in `data` | 2 | 3 |
| Batches already learned | 2 | 2 |
| What GitHub does | Prints `No new customers. Nothing to do` | Checks for drift, trains v3, then approves or rejects it |

The first upload proves that the setup works. The second shows it reacting to new data.

## The words you need

| Word | Meaning |
| --- | --- |
| Workflow | The instructions for GitHub, saved as a `.yml` file |
| Trigger | What starts the workflow, such as a push |
| Job | A group of steps that run on one computer |
| Runner | The temporary computer GitHub gives you. It is thrown away after the run |
| Step | One action, such as installing packages or running a script |
| Artifact | A file you keep from a run, such as the trained model |

## The workflow file

The file must be saved as `.github/workflows/retrain.yml`. The folder is `workflows`, with an “s”. Spaces at the start of each line matter.

```yaml
name: Retrain

# When to run: a batch file changes, or you press the button
on:
  push:
    paths:
      - "data/batch_*.csv"
  workflow_dispatch:

# Let it save results back to this repository
permissions:
  contents: write

jobs:
  retrain:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: pip install -r requirements.txt
      - run: python pipeline.py
      - uses: actions/upload-artifact@v7
        with:
          name: new-model
          path: models/*/model.joblib
          if-no-files-found: ignore
      - name: Save the reports and live.json
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add models live.json
          git diff --cached --quiet || git commit -m "Retrain on new customers"
          git push
```

| Part | What it does |
| --- | --- |
| `paths` | Starts a run only when a pushed change includes a batch file. `*` means any text, so `batch_3.csv` and `batch_4.csv` both match |
| `workflow_dispatch` | Adds a **Run workflow** button in the Actions tab |
| `permissions` | Lets the workflow push results to the repository |
| `checkout` | Copies your repository onto the runner |
| `setup-python` | Installs Python |
| `upload-artifact` | Keeps the trained model, because the runner is thrown away |
| Last step | Commits the new report and `live.json`. If nothing changed, it skips the commit |

## Part 1: the first upload

### 1. Hide batch 3

Batch 3 plays the “new customers”, so it must not be in `data` yet. Run this in the `credit-risk-platform` folder:

```
mkdir new_customers
move data\batch_3.csv new_customers
```

Train and approve v1 and v2 on your laptop before you upload. `live.json` should then say `"version": 2`.

### 2. Create two small files

`requirements.txt` tells GitHub what to install:

```
pandas
scikit-learn
```

`.gitignore` tells Git what not to upload:

```
.venv/
__pycache__/
new_customers/
models/*/model.joblib
data/clean_customers.csv
data/hard_times.csv
```

### 3. Upload the project

Create an empty public repository on GitHub, then run:

```
git init
git add .
git status
```

Check the list. It should not show `.venv`, `new_customers` or any `model.joblib`. Then:

```
git commit -m "Build credit risk platform"
git branch -M main
git remote add origin https://github.com/chungfung0816/credit-risk-platform.git
git push -u origin main
```

### 4. Read the result

1. Open the repository on GitHub and click the **Actions** tab.
2. Click the top run. It has the same name as your commit message.
3. Click **retrain**, then **Run python pipeline.py**.

The result was:

```
No new customers. Nothing to do
```

**Why?** `pipeline.py` counts 2 batch files in `data`. The report for v2 says it already learned from 2 batches. Because 2 is not more than 2, it stops:

```python
if batches <= seen:
    print("No new customers. Nothing to do")
```

## Part 2: new customers arrive

### 1. Put batch 3 back and push it

```
move new_customers\batch_3.csv data
git add data/batch_3.csv
git commit -m "Add batch 3"
git push
```

The `move` command reads as “move what, to where”. Do not run `pipeline.py` on your laptop first. If you do and then push v3’s report too, GitHub will find nothing new to do.

### 2. What GitHub does by itself

1. It sees that `data/batch_3.csv` matches the trigger and starts a run.
2. `watch.py` compares batch 3 with the customers v2 learned from.
3. `train.py` trains v3 on all 3 batches and saves its report.
4. `approve.py` compares the cost of v3 with v2.
5. The last step commits the result as “Retrain on new customers”.

### 3. The result

| Version | Customers | Cost of mistakes | Decision |
| --- | --- | --- | --- |
| v2 (live) | 15,980 | RM3,067,500 | Kept |
| v3 | 23,970 | RM3,074,000 | Rejected |

v3 cost RM6,500 more, so v2 stayed live. A rejected model still means the automation worked.

### 4. Bring the result to your laptop

```
git pull
```

GitHub added v3’s report, so your laptop needs a copy before your next push. The model file is on the run page, under **Artifacts**. GitHub deletes it after 90 days by default.

## Next time

When another batch arrives, name it `batch_4.csv`, put it in `data`, and repeat Part 2 with the new file name.

## Problems and fixes

| What you see | Likely cause | Fix |
| --- | --- | --- |
| No runs in the Actions tab | The folder is named `workflow` | Rename it: `ren .github\workflow workflows`, then commit and push |
| You pushed, but no run started | No batch file changed in that push | This is normal for code or README changes. Use the **Run workflow** button if you need a run |
| `No new customers` after adding a batch | A report for that number of batches already exists | Check `models` for a report with the same `batches` number |
| `SyntaxWarning: invalid escape sequence` | Terminal commands were pasted inside a `.py` file | Delete them from the file. They belong in the terminal |
| `git push` is rejected | GitHub has a commit your laptop does not have | Run `git pull`, then `git push` again |
| Red cross on a run | A step failed | Click the step with the cross and read its last lines |

## The same idea on AWS

| In this project | On AWS |
| --- | --- |
| Pushing a batch file | A new file in Amazon S3 |
| The `paths` trigger | An Amazon EventBridge rule |
| `retrain.yml` and `pipeline.py` | SageMaker Pipelines |
| `watch.py` | SageMaker Model Monitor |
| `models` folder and `approve.py` | SageMaker Model Registry and its approval status |
