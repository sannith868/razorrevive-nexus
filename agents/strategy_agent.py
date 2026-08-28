from agents.diagnosis_agent import DiagnosisAgent
from agents.safety_agent import SafetyAgent
from services.graph_service import RecoveryGraphService

class StrategyAgent:
    def __init__(self): self.graph=RecoveryGraphService(); self.graph.build_graph(); self.diagnosis=DiagnosisAgent(); self.safety=SafetyAgent()
    def get_transaction(self,tid):
        r=self.graph.transactions[self.graph.transactions.transaction_id==tid]
        if r.empty:raise ValueError(f"Transaction {tid} not found")
        return r.iloc[0].to_dict()
    def create_recovery_decision(self,tid):
        case=self.get_transaction(tid); diagnosis=self.diagnosis.diagnose(case); evidence=self.graph.recommend_from_graph(tid)
        action={"strategy":evidence["strategy"],"channel":case["preferred_channel"],"language":case["preferred_language"],"delay_minutes":diagnosis["recommended_delay_minutes"],"discount_percentage":0,"alternative_method":diagnosis["alternative_method"]}
        safety=self.safety.evaluate(case,action); final="stop_and_escalate" if safety["decision"]=="BLOCKED" else ("await_human_approval" if safety["requires_human_approval"] else evidence["strategy"])
        confidence=round(evidence["confidence"]*.55+diagnosis["diagnosis_confidence"]*.25+float(case["recovery_probability"])*.2,2)
        return {"transaction_id":tid,"customer_id":case["customer_id"],"amount":float(case["amount"]),"event_type":case["event_type"],"failure_reason":case["failure_reason"],"diagnosis":diagnosis,"graph_evidence":evidence,"proposed_action":action,"safety_evaluation":safety,"final_action":final,"decision_confidence":confidence,"decision_explanation":f"Graph analyzed {evidence['evidence_count']} similar cases; safety returned {safety['decision']}; final action is {final}."}

