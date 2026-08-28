from pathlib import Path
import networkx as nx
import pandas as pd

DATA=Path(__file__).resolve().parent.parent/"data"/"synthetic_transactions.csv"
class RecoveryGraphService:
    def __init__(self): self.graph=nx.MultiDiGraph(); self.transactions=pd.DataFrame()
    def build_graph(self):
        self.transactions=pd.read_csv(DATA); self.graph.clear()
        for _,r in self.transactions.iterrows():
            nodes=[(f"customer:{r.customer_id}","customer"),(f"transaction:{r.transaction_id}","transaction"),(f"product:{r.product_name}","product"),(f"method:{r.payment_method}","payment_method"),(f"failure:{r.failure_reason}","failure_reason"),(f"strategy:{r.recommended_strategy}","strategy"),(f"outcome:{'recovered' if r.recovery_success else 'not_recovered'}","outcome")]
            for n,t in nodes:self.graph.add_node(n,node_type=t,label=n.split(":",1)[1])
            c,t,p,m,f,s,o=[n for n,_ in nodes]
            for a,b,rel in [(c,t,"ATTEMPTED"),(t,p,"FOR_PRODUCT"),(t,m,"USED_METHOD"),(t,f,"FAILED_BECAUSE"),(t,s,"RECOMMENDED"),(s,o,"RESULTED_IN")]: self.graph.add_edge(a,b,relationship=rel)
        return self.graph
    def find_similar_cases(self,tid,limit=25):
        if self.transactions.empty:self.build_graph()
        selected=self.transactions[self.transactions.transaction_id==tid]
        if selected.empty:return []
        r=selected.iloc[0]; c=self.transactions[self.transactions.transaction_id!=tid].copy(); c["similarity_score"]=0
        for col,score in [("failure_reason",4),("payment_method",3),("event_type",2),("product_category",1)]: c.loc[c[col]==r[col],"similarity_score"]+=score
        c.loc[(c.amount-r.amount).abs()<=r.amount*.25,"similarity_score"]+=1
        return c.sort_values(["similarity_score","recovery_success","recovery_probability"],ascending=False).head(limit).to_dict("records")
    def recommend_from_graph(self,tid):
        cases=pd.DataFrame(self.find_similar_cases(tid))
        if cases.empty:return {"strategy":"human_review","confidence":0,"evidence_count":0,"explanation":"No similar cases"}
        ok=cases[cases.recovery_success==True]
        if ok.empty:return {"strategy":"gentle_reminder","confidence":.35,"evidence_count":len(cases),"explanation":"No successful similar cases"}
        counts=ok.groupby("recommended_strategy").size().sort_values(ascending=False); best=counts.index[0]; wins=int(counts.iloc[0])
        return {"strategy":best,"confidence":round(min(.95,.45+wins/len(cases)*.5),2),"evidence_count":len(cases),"successful_similar_cases":len(ok),"explanation":f"{best} worked in {wins} similar successful cases."}
    def get_summary(self):
        if not self.graph:self.build_graph()
        return {"total_nodes":self.graph.number_of_nodes(),"total_relationships":self.graph.number_of_edges(),"customers":self.transactions.customer_id.nunique(),"transactions":len(self.transactions)}

