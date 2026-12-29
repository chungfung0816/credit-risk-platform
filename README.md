# Credit risk platform

**In short:** when new customer data arrives, GitHub trains a new credit risk model, compares it with the current one, and uses it only if its mistakes cost the bank less.

## Part of a series

1. [Credit risk service](https://github.com/chungfung0816/credit-risk-service): predicts who may miss a payment
2. [Credit risk assistant](https://github.com/chungfung0816/credit-risk-assistant): answers questions from a credit risk document
3. **Credit risk platform** (this project): retrains and checks the model automatically

## How it works

| Step | File | What it does |
|---|---|---|
| 1. Start | `.github/workflows/retrain.yml` | Runs when a new `data/batch_*.csv` is pushed |
| 2. Watch | `watch.py` | Warns if the new customers look different (PSI drift score) |
| 3. Train | `train.py` | Trains a random forest and saves a report for each version |
| 4. Approve | `approve.py` | Makes the new model live only if it costs less |
| 5. Roll back | `rollback.py` | Goes back to the previous version |

`pipeline.py` runs steps 2 to 4 in order. You run `rollback.py` by hand.

## Results

All versions were tested on the same customers, who were never used for training.

| Version | Customers | Recall | Cost of mistakes | Decision |
|---|---|---|---|---|
| v1 | 7,990 | 0.588 | RM3,149,500 | Approved first |
| **v2 (live)** | 15,980 | 0.604 | **RM3,067,500** | Approved |
| v3 | 23,970 | 0.603 | RM3,074,000 | Rejected |

The costs are my assumptions: RM5,000 for each missed bad customer and RM500 for each false alarm.

## What I learned

- **More data is not always better.** v3 learned from the most customers but cost slightly more, so the system kept v2.
- **Fairness had a small cost.** Removing sex, age and marriage raised v2's cost by about 1%. I chose the fairer model.
- **Drift can be caught early.** I made test data with halved credit limits and later payments, and `watch.py` flagged both columns.

## How to run it (Windows)

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python watch.py data/batch_3.csv
    .venv\Scripts\python pipeline.py

The last command prints `No new customers. Nothing to do` until a new batch is added.

## Limits and next steps

- v2 and v3 are very close, so the gap could be luck. A bank would test on more customers.
- I compared all versions on the same test customers. New customers may give different results.
- A drift warning is only printed. It does not stop the training.
- The model files are not in this repository, only their reports.
- Next: rebuild it on AWS with SageMaker Pipelines, Model Registry and Model Monitor.

## Data

Yeh, I. (2009), [Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients), UCI Machine Learning Repository. 30,000 customers in Taiwan, 2005.