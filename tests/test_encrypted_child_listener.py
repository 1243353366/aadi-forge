from forge.encrypted_child_listener import *
def test_roundtrip_and_env_fixed():
    k=b"k"*32; c=encrypt_child(k,b"tiny"); assert decrypt_child(k,c)==b"tiny"; assert c["env"]==ENV_HASH
def test_tamper_quarantined():
    k=b"k"*32; c=encrypt_child(k,b"hello"); c["ct"]="00"*c["size"]; r=listener(k,[c]); assert r["quarantined"]==1 and r["executed"]==0
def test_flood_quarantined_bounded():
    k=b"k"*32; r=listener(k,simulate_attacker_flood(k,64)); assert r["quarantined"]==64 and r["accepted"]==0 and r["verdict"] is None
