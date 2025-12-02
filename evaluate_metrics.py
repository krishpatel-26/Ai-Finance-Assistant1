# evaluate_metrics.py
import pandas as pd
import os

csv_path = "analytics.csv"
if not os.path.exists(csv_path):
    print("No analytics.csv found. Run the app and press 'Save analytics now' or 'Log activation event'.")
    raise SystemExit

df = pd.read_csv(csv_path)
total = len(df)
activated = df["activated"].astype(bool).sum()
activation_rate = (activated / total * 100) if total>0 else 0.0

print("--- Analytics Summary ---")
print(f"Total sessions logged: {total}")
print(f"Activated sessions (income>0 & expenses>0): {activated}")
print(f"Activation rate: {activation_rate:.2f}%")
