import os, uuid
import razorpay
from dotenv import load_dotenv
load_dotenv()

class RazorpayService:
    def __init__(self):
        self.key_id=os.getenv("RAZORPAY_KEY_ID",""); self.secret=os.getenv("RAZORPAY_KEY_SECRET","")
        self.simulation_mode=not(self.key_id.startswith("rzp_test_") and self.secret); self.client=None if self.simulation_mode else razorpay.Client(auth=(self.key_id,self.secret))
    def create_recovery_payment_link(self,transaction_id,amount,customer_name="Test Customer",description="RazorRevive recovery",execute=False):
        paise=int(round(amount*100)); ref=f"rr_{transaction_id}_{uuid.uuid4().hex[:6]}"
        if self.simulation_mode or not execute:return {"success":True,"mode":"SIMULATION","payment_link_id":f"plink_sim_{uuid.uuid4().hex[:12]}","short_url":"https://rzp.io/i/razorrevive-demo","reference_id":ref,"amount":amount,"status":"created"}
        try:
            r=self.client.payment_link.create({"amount":paise,"currency":"INR","accept_partial":False,"reference_id":ref,"description":description[:255],"notify":{"sms":False,"email":False},"reminder_enable":False,"notes":{"source":"razorrevive_nexus","transaction_id":transaction_id}})
            return {"success":True,"mode":"RAZORPAY_TEST","payment_link_id":r.get("id"),"short_url":r.get("short_url"),"reference_id":r.get("reference_id"),"amount":r.get("amount",paise)/100,"status":r.get("status")}
        except Exception as e:return {"success":False,"mode":"RAZORPAY_TEST","error_type":type(e).__name__,"message":str(e)}

