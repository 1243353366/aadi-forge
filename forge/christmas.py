"""10. Christmas edition decision helper. DATA ONLY: no scraping, no
purchase, no live price claim. Input is supplied data; decision is Aadi's.
Rules: PS5 physical only, never digital, never GTA, modern not-hard RPG."""
def evaluate(item):
    name=str(item.get("name","")); reasons=[]; unknown=[]
    norm=name.lower().replace(".","").replace("-"," ")
    if "gta" in norm.split() or "grand theft" in norm: reasons.append("GTA excluded")
    fmt=str(item.get("format","")).strip().lower()
    if fmt=="digital": reasons.append("digital excluded, physical only")
    if str(item.get("platform","")).upper()=="PS5" and fmt not in ("","physical"):
        reasons.append("PS5 must be physical disc")
    for field in ("platform","format","genre","difficulty","era"):
        if not item.get(field): unknown.append(field)
    if item.get("genre") and str(item["genre"]).lower()!="rpg": reasons.append("not RPG")
    if item.get("difficulty") and str(item["difficulty"]).lower() in ("hard","punishing","soulslike"): reasons.append("hard excluded")
    if item.get("era") and str(item["era"]).lower() in ("retro","remake"): reasons.append("retro/remake excluded")
    return {"name":name,"price_supplied":item.get("price"),"edition":item.get("edition"),
      "eligible":not reasons and not unknown,"reasons":reasons,"unknown_fields":unknown,"decision":None,
      "note":"Supplied price may be stale; recheck live before quoting. Helper never edits the list."}
def compare(a,b):
    return {"a":evaluate(a),"b":evaluate(b),"decision":None,
      "open_question":"Swap one, both, or keep current editions? Aadi's call."}
