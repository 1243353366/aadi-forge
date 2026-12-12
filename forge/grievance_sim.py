"""2. Grievance archive simulator. SYNTHETIC ONLY. No real person, no diagnosis.
Models rumination archive growth/decay and coalition recruitment as counts."""
import random
def simulate(seed=7,days=30,initial_archive=5,rumination=0.6,recruitment=0.1,decay=0.05):
    if not (0<=rumination<=1 and 0<=recruitment<=1 and 0<=decay<=1): raise ValueError("rates 0..1")
    if days<0 or days>3650: raise ValueError("days bounded 0..3650")
    rng=random.Random(seed); archive=float(initial_archive); coalition=1; series=[]
    for d in range(days):
        # intermittent reinforcement: occasional archive hit spikes rumination
        hit=1.0 if rng.random()<0.2 else 0.0
        archive=max(0.0,archive*(1-decay)+rumination*(1+hit))
        if rng.random()<recruitment and archive>10: coalition+=1
        series.append({"day":d,"archive_items":round(archive,3),"coalition_size":coalition,"synthetic":True})
    return {"synthetic":True,"label":"SYNTHETIC - not a person, not a diagnosis",
      "series":series,"verdict":None,
      "alternatives":["ordinary record-keeping","legitimate complaint process","grievance rumination (hypothesis)"],
      "falsifier":"archive decays and coalition does not grow under same rates"}
