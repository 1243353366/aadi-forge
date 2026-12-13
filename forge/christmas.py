"""10. Christmas edition decision helper. DATA ONLY: no scraping, no
purchase, no live price claim. Input is supplied data; decision is Aadi's.
Rules: PS5 physical only, never digital, never GTA, modern not-hard RPG."""
def evaluate(item):
    name=str(item.get("name","")); reasons=[]; unknown=[]
    norm=name.lower().replace(".","").replace("-"," ")
    if any(t.startswith("gta") for t in norm.split()) or "grand theft" in norm: reasons.append("GTA excluded")
    fmt=str(item.get("format","")).strip().lower()
    platform=str(item.get("platform","")).strip().upper()
    if platform and not (platform.startswith("PS5") or platform.startswith("PLAYSTATION 5")): reasons.append("not PS5")
    if "digital" in fmt: reasons.append("digital excluded, physical only")
    elif fmt and "physical" not in fmt and fmt!="disc": reasons.append("physical disc only")
    for field in ("platform","format","genre","difficulty","era"):
        if not item.get(field): unknown.append(field)
    genre=str(item.get("genre","")).strip().lower()
    if genre and ("rpg" not in genre.split() and not genre.endswith("rpg") or "non-rpg" in genre or "not an rpg" in genre or "not rpg" in genre): reasons.append("not RPG")
    if item.get("difficulty") and any(w in str(item["difficulty"]).strip().lower().split() for w in ("hard","punishing","soulslike")) and "not hard" not in str(item["difficulty"]).strip().lower(): reasons.append("hard excluded")
    if item.get("era") and any(w in str(item["era"]).strip().lower() for w in ("retro","remake","remaster")): reasons.append("retro/remake excluded")
    return {"name":name,"price_supplied":item.get("price"),"edition":item.get("edition"),
      "eligible":not reasons and not unknown,"reasons":list(dict.fromkeys(reasons)),"unknown_fields":unknown,"decision":None,
      "note":"Supplied price may be stale; recheck live before quoting. Helper never edits the list."}
def compare(a,b):
    return {"a":evaluate(a),"b":evaluate(b),"decision":None,
      "open_question":"Swap one, both, or keep current editions? Aadi's call."}
