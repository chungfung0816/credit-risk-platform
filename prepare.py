#  py -m venv .venv
#  .venv\Scripts\python -m pip install pandas scikit-learn

import pandas as pd
from sklearn.model_selection import train_test_split

customers = pd.read_csv("data/clean_customers.csv")

# 1. Keep 20% of customers for testing. No model ever trains on them
rest, test = train_test_split(
    customers, test_size=0.2, stratify=customers["defaulted"], random_state=42
)
test.to_csv("data/test.csv", index=False)
print("Test customers:", len(test))

# 2. Cut the rest into 3 batches, as if new customers arrive each month
size = len(rest) // 3
for number in range(1, 4):
    batch = rest.iloc[(number - 1) * size : number * size]
    batch.to_csv(f"data/batch_{number}.csv", index=False)
    print("Batch", number, "customers:", len(batch))
