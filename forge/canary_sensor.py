"""5. Canary aggregate sensor. Counts only: no IP, no identity, no text,
no fingerprint, no external callback. Allowlisted event kinds, capped."""
KINDS={"canary_hit","tarpit_routed","tamper_detected","legitimate_pass"}
class Sensor:
    def __init__(self,cap=10000):
        if isinstance(cap,bool) or not isinstance(cap,int) or cap<=0: raise ValueError("cap positive int")
        self.cap=cap; self.counts={k:0 for k in KINDS}; self.dropped=0
    def record(self,kind):
        if kind not in KINDS: raise ValueError(f"kind not allowlisted: {kind}")
        if sum(self.counts.values())>=self.cap: self.dropped+=1; return False
        self.counts[kind]+=1; return True
    def export(self):
        return {"counts":dict(self.counts),"dropped_over_cap":self.dropped,
          "identity_collected":False,"ip_collected":False,"text_collected":False,
          "external_callback":False,"verdict":None,
          "note":"Aggregate only. A hit is a lead about tooling/behaviour, never a person."}
