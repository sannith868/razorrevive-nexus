from pathlib import Path
from datetime import datetime, timedelta
import random
import numpy as np
import pandas as pd
from faker import Faker

SEED=42; N=1000; random.seed(SEED); np.random.seed(SEED); fake=Faker("en_IN"); Faker.seed(SEED)
ROOT=Path(__file__).resolve().parent.parent; DATA=ROOT/"data"

def main():
    events={"payment_failed":["bank_server_timeout","upi_app_timeout","network_error","insufficient_balance","incorrect_otp","card_blocked"],"checkout_abandoned":["customer_closed_checkout","price_hesitation","payment_method_unavailable","checkout_friction"],"invoice_overdue":["forgot_to_pay","approval_pending","invoice_disputed","cash_flow_delay"]}
    products=[("Electronics","Wireless Earbuds"),("Electronics","Smart Watch"),("Fashion","Premium Sneakers"),("Education","AI Certification Course"),("SaaS","Business Analytics Plan"),("Health","Fitness Subscription"),("Home","Smart Desk Lamp"),("Fashion","Travel Backpack")]
    rows=[]
    for i in range(N):
        event=random.choices(list(events),weights=[48,34,18])[0]; reason=random.choice(events[event]); category,product=random.choice(products); amount=round(float(np.clip(np.random.lognormal(7.7,.75),299,49999)),2); previous=random.randint(0,8); attempts=random.randint(0,3)
        score=.45+(.12 if event=="payment_failed" else .04 if event=="checkout_abandoned" else -.05)+(.13 if reason in {"bank_server_timeout","upi_app_timeout","network_error","customer_closed_checkout"} else 0)-(.18 if reason in {"insufficient_balance","card_blocked","invoice_disputed"} else 0)+(.1 if previous>=3 else 0)-(.12 if attempts>=3 else 0); score=round(float(np.clip(score,.08,.95)),2)
        strategy="smart_retry" if score>=.78 else "personalized_payment_link" if score>=.6 else "payment_method_recommendation" if score>=.42 else "human_escalation" if event=="invoice_overdue" else "gentle_reminder"; success=random.random()<score*.58
        rows.append({"transaction_id":f"txn_sim_{i+1:05d}","customer_id":f"cust_sim_{random.randint(1,420):04d}","customer_name":fake.first_name(),"city":random.choice(["Hyderabad","Bengaluru","Mumbai","Delhi","Pune","Chennai"]),"product_category":category,"product_name":product,"amount":amount,"currency":"INR","payment_method":random.choice(["UPI","Credit Card","Debit Card","Net Banking","Wallet"]),"event_type":event,"failure_reason":reason,"previous_successful_payments":previous,"previous_recovery_attempts":attempts,"preferred_language":random.choices(["English","Hinglish","Hindi"],weights=[45,40,15])[0],"preferred_channel":random.choices(["WhatsApp","Email","In-App"],weights=[55,25,20])[0],"recovery_probability":score,"recommended_strategy":strategy,"discount_percentage":0,"human_approval_required":amount>=20000,"recovery_success":success,"recovered_amount":amount if success else 0,"event_timestamp":(datetime.now()-timedelta(minutes=random.randint(10,20160))).isoformat(timespec="seconds"),"data_source":"synthetic_simulation"})
    df=pd.DataFrame(rows); DATA.mkdir(exist_ok=True); df.to_csv(DATA/"synthetic_transactions.csv",index=False)
    ok=df[df.recovery_success].copy(); history=pd.DataFrame({"intervention_id":[f"int_sim_{i+1:05d}" for i in range(len(ok))],"transaction_id":ok.transaction_id,"customer_id":ok.customer_id,"strategy":ok.recommended_strategy,"outcome":"recovered","recovered_amount":ok.recovered_amount}); history.to_csv(DATA/"intervention_history.csv",index=False)
    print(f"Created {len(df)} transactions; at risk Rs.{df.amount.sum():,.2f}; simulated recovery Rs.{df.recovered_amount.sum():,.2f}")

if __name__=="__main__": main()
