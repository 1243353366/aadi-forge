"""Pixel experiment, bounded translation.
Question asked: can the tollbooth pixel cause AI/gallery scrapers to be
charged? ANSWER IN CODE: this module does NOT do that. No external
callbacks, no third-party requests, no causing charges to others, ever.
What it does: own-endpoint cost/token accounting SIMULATOR. You disclose
logging before the click, serve bounded decoy content from YOUR endpoint,
and account the token/context cost a visitor's own client chose to spend
fetching it. Cost lands on whoever chose to fetch; you never bill,
trigger, or amplify anyone's AI/gallery account."""
MAX_BYTES=65536; MAX_TOKENS=16384
def account(bytes_served,disclosed,own_endpoint=True,external_callback=False):
    if not all(isinstance(x,bool) for x in (disclosed,own_endpoint,external_callback)): raise TypeError("flags must be bool")
    if isinstance(bytes_served,bool) or not isinstance(bytes_served,int): raise TypeError("bytes int")
    if external_callback: raise ValueError("external callbacks refused")
    if not own_endpoint: raise ValueError("own endpoint only")
    if not disclosed: raise ValueError("disclosure before click required; README-only insufficient")
    if bytes_served<0 or bytes_served>MAX_BYTES: raise ValueError(f"bounded 0..{MAX_BYTES} bytes")
    est_tokens=min(MAX_TOKENS,bytes_served//4)
    return {"bytes_served":bytes_served,"estimated_context_tokens":est_tokens,
      "charged_to_others":False,"external_callback":False,"disclosed":True,
      "attribution":"tooling/behaviour lead, never a person (shared IP/VPN/CGNAT)",
      "verdict":None,
      "note":"Simulator accounting only. No request was made; nobody was charged."}
