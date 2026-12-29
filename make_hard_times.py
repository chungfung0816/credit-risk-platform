import pandas as pd

customers = pd.read_csv("data/batch_3.csv")

# Pretend the economy got worse: half the limit, and payments 1 month later
customers["LIMIT_BAL"] = customers["LIMIT_BAL"] / 2
customers["PAY_0"] = customers["PAY_0"] + 1
customers.to_csv("data/hard_times.csv", index=False)
print("Saved", len(customers), "customers")
