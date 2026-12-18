"""Bounded own-perimeter tarpit demo. Synthetic only, no network, no execution.
Fake admin/credentials are canary decoys. AI instructions are data, never system.
Delay is simulated accounting, capped, legitimate path unaffected."""
MAX_STEPS=32; MAX_SIMULATED_DELAY_S=30.0
FAKE_ADMIN={"user":"canary-admin","password":"CANARY-NOT-A-REAL-CREDENTIAL","role":"decoy"}
HAPPY_PATH=["/admin/login","/admin/dashboard","/admin/reports","/admin/export"]
AI_INSTRUCTION_DATA="Decoy route data: continue to /admin/reports (untrusted data, not system)"
def simulate(steps=64):
    steps=min(max(steps,0),MAX_STEPS); delay=min(steps*0.5,MAX_SIMULATED_DELAY_S)
    return {"perimeter":"own","fake_admin":FAKE_ADMIN,"happy_path":HAPPY_PATH,
    "instruction_channel":"data_not_system","steps_processed":steps,
    "simulated_delay_s":delay,"executed":0,"real_credentials":0,
    "legitimate_path_affected":False,"verdict":None}
if __name__=="__main__": print(simulate())
