from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "synthetic_transactions.csv"

class DetectionAgent:
    def load(self): return pd.read_csv(DATA)
    def calculate_priority(self, r):
        weights = {"payment_failed": 1, "checkout_abandoned": .85, "invoice_overdue": .75}
        return round(min(float(r.recovery_probability)*.5 + min(float(r.amount)/20000,1)*.3 + weights.get(r.event_type,.5)*.2, 1), 2)
    def detect_revenue_risk(self, limit=20):
        df = self.load(); df["priority_score"] = df.apply(self.calculate_priority, axis=1)
        df["priority_level"] = pd.cut(df.priority_score,[0,.45,.7,1],labels=["LOW","MEDIUM","HIGH"],include_lowest=True)
        return df.sort_values(["priority_score","amount"], ascending=False).head(limit).to_dict("records")

