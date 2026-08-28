from agents.detection_agent import DetectionAgent
from agents.strategy_agent import StrategyAgent
from agents.safety_agent import SafetyAgent
def test_detection(): assert len(DetectionAgent().detect_revenue_risk(5))==5
def test_strategy(): assert StrategyAgent().create_recovery_decision("txn_sim_00001")["graph_evidence"]["evidence_count"]>0
def test_safety_blocks(): assert SafetyAgent().evaluate({"transaction_id":"x","amount":1,"previous_recovery_attempts":3,"failure_reason":"network_error"},{"delay_minutes":30,"discount_percentage":0})["decision"]=="BLOCKED"
