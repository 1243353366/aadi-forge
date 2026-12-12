"""4. Chimera self-flag calibration fix concept.
Problem found: probabilities saturate on repo text, self-flag never fires.
Fix: temperature scaling fitted on dev split + margin/entropy flag on
CALIBRATED probability, so saturation alone cannot suppress the flag."""
import math
def _clip(p): return min(0.999,max(0.001,p))
def temperature_scale(p,T):
    if T<=0: raise ValueError("T>0")
    z=math.log(_clip(p)/(1-_clip(p)))/T
    return 1/(1+math.exp(-z))
def brier(pairs): return sum((p-y)**2 for p,y in pairs)/len(pairs) if pairs else None
def ece(pairs,bins=5):
    if not pairs: return None
    total=0.0
    for b in range(bins):
        lo,hi=b/bins,(b+1)/bins
        s=[(p,y) for p,y in pairs if lo<=p<hi or (b==bins-1 and p==1.0)]
        if s: total+=len(s)/len(pairs)*abs(sum(p for p,_ in s)/len(s)-sum(y for _,y in s)/len(s))
    return total
def fit_temperature(dev,grid=(0.5,1,1.5,2,3,4,6,8)):
    if not dev: raise ValueError("dev pairs required")
    return min(grid,key=lambda T:brier([(temperature_scale(p,T),y) for p,y in dev]))
def flag(p_cal,margin=0.25):
    """Flag uncertain calibrated predictions: |p-0.5|<margin (default
    flags 0.25..0.75). Raw 0.999 at T=8 calibrates to ~0.70, flagged."""
    return abs(p_cal-0.5)<margin
def _validate(pairs):
    for p,y in pairs:
        if not (0<=p<=1) or y not in (0,1): raise ValueError("pairs must be p in [0,1], y in {0,1}")
def evaluate(dev,heldout):
    _validate(dev); _validate(heldout)
    T=fit_temperature(dev)
    cal=[(temperature_scale(p,T),y) for p,y in heldout]
    flagged=[(p,y) for p,y in cal if flag(p)]
    errors=[(p,y) for p,y in cal if (p>=0.5)!=bool(y)]
    captured=sum(1 for p,y in errors if flag(p))
    return {"temperature":T,"heldout_n":len(heldout),
      "brier_raw":brier(heldout),"brier_calibrated":brier(cal),
      "ece_calibrated":ece(cal),"flag_rate":len(flagged)/len(cal) if cal else None,
      "error_capture":captured/len(errors) if errors else None,"verdict":None,
      "note":"Concept on supplied pairs; small-n smoke, not validation. No promotion without held-out replication."}
