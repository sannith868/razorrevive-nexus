from services.razorpay_service import RazorpayService
if __name__=="__main__":
    s=RazorpayService(); r=s.create_recovery_payment_link("txn_sim_00756",15903.37,"Test Customer",execute=False)
    print("Payment Link Result"); [print(f"{k}: {v}") for k,v in r.items()]

