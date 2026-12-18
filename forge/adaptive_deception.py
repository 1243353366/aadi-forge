"""AI-vs-AI adaptive deception simulation. Own perimeter, synthetic, no network.
Defensive generator produces plausible enterprise noise; attacker planner is
simulated consuming bounded decoy steps. No outbound flood, no execution."""
MAX_ROUNDS=16
DECOYS=["fake OpenAPI v2","decoy error: retry with trace id","branching workflow: approvals","canary report export"]
def simulate(rounds=64):
    rounds=min(max(rounds,0),MAX_ROUNDS)
    return {"perimeter":"own_honeypot","rounds":rounds,"decoys_served":[DECOYS[i%len(DECOYS)] for i in range(rounds)],
    "outbound_flood":False,"executed":0,"real_data":0,"gibberlink_handshake":False,
    "note":"plausible noise, not secret AI language; truncation/step limits cap cost","verdict":None}
if __name__=="__main__": print(simulate())
