class DiagnosisAgent:
    MAP = {
        "bank_server_timeout": ("temporary_bank_failure",30,"UPI or another bank account"),
        "upi_app_timeout": ("temporary_upi_failure",30,"another UPI app or card"),
        "network_error": ("temporary_network_failure",30,"retry the same method"),
        "insufficient_balance": ("funding_constraint",120,"another account or card"),
        "incorrect_otp": ("authentication_failure",30,"UPI or retry authentication"),
        "card_blocked": ("restricted_method",30,"human review"),
        "customer_closed_checkout": ("checkout_abandonment",30,"direct Payment Link"),
        "price_hesitation": ("purchase_hesitation",60,"value reminder"),
        "payment_method_unavailable": ("method_unavailable",30,"alternative method"),
        "checkout_friction": ("checkout_experience",30,"direct Payment Link"),
        "forgot_to_pay": ("invoice_reminder",60,"invoice Payment Link"),
        "approval_pending": ("business_approval",1440,"human follow-up"),
        "invoice_disputed": ("invoice_dispute",0,"human escalation"),
        "cash_flow_delay": ("cash_flow_constraint",1440,"scheduled reminder"),
    }
    def diagnose(self, case):
        cat, delay, alt = self.MAP.get(case.get("failure_reason"),("unknown_failure",0,"human review"))
        return {"transaction_id":case["transaction_id"],"diagnosis_category":cat,"diagnosis_confidence":.88 if cat!="unknown_failure" else .35,"recommended_delay_minutes":delay,"alternative_method":alt}

