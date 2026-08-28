from agents.strategy_agent import StrategyAgent
class CommunicationAgent:
    def __init__(self):self.agent=StrategyAgent()
    def generate_message(self,tid,link="https://rzp.io/i/razorrevive-demo"):
        d=self.agent.create_recovery_decision(tid); c=self.agent.get_transaction(tid); s=d["safety_evaluation"]
        if s["decision"]!="APPROVED":return {"message_generated":False,"delivery_status":s["decision"],"reason":"Safety policy requires review"}
        name=str(c["customer_name"]).split()[0]; amount=f"₹{float(c['amount']):,.2f}"; product=c["product_name"]; alt=d["diagnosis"]["alternative_method"]
        if c["preferred_language"]=="Hinglish":msg=f"Hi {name}, aapka {product} ke liye {amount} payment complete nahi hua. {alt} se securely retry karein: {link}. Already paid ho toh ignore karein. Reply STOP to opt out."
        elif c["preferred_language"]=="Hindi":msg=f"नमस्ते {name}, {product} के लिए {amount} भुगतान पूरा नहीं हुआ। सुरक्षित रूप से दोबारा प्रयास करें: {link}। भुगतान हो चुका है तो संदेश अनदेखा करें।"
        else:msg=f"Hi {name}, your {amount} payment for {product} was not completed. Securely retry using {alt}: {link}. If already paid, ignore this message. Reply STOP to opt out."
        return {"message_generated":True,"delivery_status":"READY","channel":c["preferred_channel"],"language":c["preferred_language"],"message":msg,"scheduled_after_minutes":s["safe_delay_minutes"]}

