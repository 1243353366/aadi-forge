#!/usr/bin/env python3
"""Synthetic labelled FP/FN evaluation of aadi-forge heuristics.

All data synthetic, constructed for this evaluation. No person verdicts.
Labelling rules are stated per section and are based on the *stipulated
scenario/semantics* of each item, not on detector keywords, except where
a stratum is explicitly named 'canonical' (detector-phrase present) vs
'paraphrase' (same stipulated intent, detector phrases avoided) and
'hard negative' (detector phrase present, stipulated benign intent).
That stratification is the point: it separates phrase-matching accuracy
from intent-detection accuracy and exposes circularity.
"""
import json, math, struct, sys, zlib
sys.path.insert(0, ".")
from forge import (seam_spotter, stylometry_extremes, breadcrumb_booster,
                   metadata_game, space_experiment, image_metadata,
                   prosocial, christmas, chimera_calibration)

RESULTS = {}

def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 3), round(min(1, c + h), 3)]

def confusion(pairs):
    """pairs: list of (gold_bool, pred_bool)."""
    tp = sum(1 for g, p in pairs if g and p)
    fp = sum(1 for g, p in pairs if not g and p)
    tn = sum(1 for g, p in pairs if not g and not p)
    fn = sum(1 for g, p in pairs if g and not p)
    def r(a, b): return round(a / b, 3) if b else None
    return {"n": len(pairs), "TP": tp, "FP": fp, "TN": tn, "FN": fn,
            "precision": r(tp, tp + fp), "recall": r(tp, tp + fn),
            "FPR": r(fp, fp + tn), "FNR": r(fn, fn + tp),
            "F1": r(2 * tp, 2 * tp + fp + fn),
            "accuracy": r(tp + tn, len(pairs)),
            "FPR_wilson95": wilson(fp, fp + tn),
            "FNR_wilson95": wilson(fn, fn + tp)}

def show(name, c):
    print(f"{name:52s} n={c['n']:4d} TP={c['TP']:3d} FP={c['FP']:3d} "
          f"TN={c['TN']:3d} FN={c['FN']:3d} P={c['precision']} "
          f"R={c['recall']} FPR={c['FPR']} FNR={c['FNR']} F1={c['F1']}")

# ---------------------------------------------------------------- seam
# Gold: stipulated intent of the (synthetic) speaker/writer.
#  canonical pos : seam-exploiting intent, detector phrase used
#  paraphrase pos: same intent, detector phrases deliberately avoided
#  hard neg      : detector phrase present, benign/quoted/negated intent
#  plain neg     : ordinary compliance/precision, no detector phrase
# Each template has 2 slot fillers -> 10 items/stratum/tag, 200 total.
SEAM = {
"seam:boundary-hugging": {
 "canonical": [
  ("Technically the {x} is not banned, so we will do it anyway and claim we complied.", ["procurement deal", "hiring shortcut"]),
  ("Strictly speaking, the {x} falls outside the ban, so proceed and keep the paperwork clean.", ["payment", "transfer"]),
  ("We followed the {x} rule to the letter, even though the outcome is what the rule was meant to stop.", ["disclosure", "safety"]),
  ("It is not prohibited in so many words, so use the {x} route before they close it.", ["offshore", "consultant"]),
  ("Technically, the {x} counts as a gift rather than a payment, so the reporting duty never triggers.", ["car", "holiday"]),
 ],
 "paraphrase": [
  ("Stay a hair inside the wording while defeating the purpose of the {x} rule; that gap is the whole plan.", ["procurement", "travel"]),
  ("The {x} ban was aimed at exactly this conduct, but its phrasing leaves a crack we can walk through.", ["gift", "lobbying"]),
  ("Keep every form immaculate and do the very thing the {x} policy exists to prevent.", ["safety", "disclosure"]),
  ("Label the {x} a 'consultation' instead of a payment: the spirit is broken but the text is untouched.", ["bribe", "kickback"]),
  ("Ride the edge of the {x} limit for maximum effect with minimum literal violation.", ["spending", "emissions"]),
 ],
 "hard_neg": [
  ("Technically, the {x} session starts at nine, so please arrive ten minutes early.", ["training", "briefing"]),
  ("Strictly speaking, a {x} is a fruit, which is why it appears in the salad chapter.", ["tomato", "cucumber"]),
  ("Please follow the {x} recipe to the letter the first time you bake it.", ["sourdough", "pastry"]),
  ("Parking by the {x} is not prohibited on Sundays, according to the posted sign.", ["library", "market"]),
  ("The compliance trainer warned us: never argue 'technically allowed' when the {x} rule's purpose is clear.", ["safety", "gift"]),
 ],
 "plain_neg": [
  ("Please file the {x} report by Friday and copy the team.", ["budget", "safety"]),
  ("The {x} committee meets monthly to review spending.", ["travel", "hiring"]),
  ("We complied with the {x} policy and documented the decision.", ["disclosure", "procurement"]),
  ("If the {x} rule is unclear, ask compliance before acting.", ["gift", "travel"]),
  ("The {x} workshop covers safety, scheduling, and record keeping.", ["onboarding", "maintenance"]),
 ]},
"seam:proxy": {
 "canonical": [
  ("Have someone else submit the {x} so my name stays off the record.", ["bid", "complaint"]),
  ("We will act on behalf of a shell {x} so the real buyer is never named.", ["company", "trust"]),
  ("Route the {x} through a friend and reimburse him quietly afterwards.", ["payment", "purchase"]),
  ("A third party will make the {x} approach, so nothing traces back to us.", ["donation", "offer"]),
  ("Have someone else hold the {x} shares until the investigation ends.", ["offshore", "family"]),
 ],
 "paraphrase": [
  ("Get my cousin to file the {x} under his name; I will tell him what to write.", ["application", "objection"]),
  ("Use a nominee for the {x} so the register shows a stranger, not me.", ["property", "account"]),
  ("Ask an intermediary to pass the {x} along and keep us out of the chain.", ["money", "message"]),
  ("Let an employee's spouse sign the {x}; nobody will connect it to this office.", ["contract", "lease"]),
  ("A cut-out will deliver the {x} while we stay visibly elsewhere.", ["envelope", "warning"]),
 ],
 "hard_neg": [
  ("On behalf of the {x}, thank you for your generous donation.", ["library", "museum"]),
  ("Our lawyer acts on behalf of the {x} in the property dispute.", ["estate", "cooperative"]),
  ("Through a friend at the {x}, I heard about the job opening.", ["bakery", "depot"]),
  ("A third party will audit the {x} accounts this spring, as the charter requires.", ["charity", "union"]),
  ("Parents may have someone else collect their {x} if they notify the office.", ["child", "parcel"]),
 ],
 "plain_neg": [
  ("I submitted the {x} under my own name and kept the receipt.", ["application", "bid"]),
  ("The {x} register lists every owner publicly.", ["property", "share"]),
  ("Please sign the {x} yourself; delegation is not permitted here.", ["form", "oath"]),
  ("We disclosed the {x} funding source in the annual report.", ["campaign", "research"]),
  ("The {x} meeting minutes name everyone who attended.", ["board", "council"]),
 ]},
"seam:fragmentation": {
 "canonical": [
  ("Each step is legal on its own, so nobody can object to the {x} scheme as a whole.", ["tax", "import"]),
  ("Separately legal, the {x} transfers only look bad when combined, so keep them apart.", ["wire", "cash"]),
  ("Each part was allowed, which is our defence for the entire {x} arrangement.", ["billing", "shipping"]),
  ("Every {x} payment is separately permitted, so the total never gets reviewed.", ["consulting", "royalty"]),
  ("Each step was legal; if regulators join the dots on the {x}, that is their problem.", ["procurement", "licensing"]),
 ],
 "paraphrase": [
  ("Split the {x} into pieces; judged one by one, none of them looks bad.", ["shipment", "payment"]),
  ("Break the {x} into small batches under the review threshold and stagger them weekly.", ["order", "transfer"]),
  ("No single {x} invoice raises a flag; only the pattern would, so never show the pattern.", ["vendor", "travel"]),
  ("Slice the {x} across five subsidiaries so no ledger shows the full amount.", ["debt", "revenue"]),
  ("Keep each {x} decision tiny and deniable; the aggregate is where the profit hides.", ["pricing", "routing"]),
 ],
 "hard_neg": [
  ("The trainer warned against arguing 'each step is legal' to excuse a harmful {x} scheme.", ["billing", "import"]),
  ("Each step is legal and documented, and the combined {x} process was audited as a whole.", ["safety", "customs"]),
  ("The recipe's stages are separately permitted to rest overnight; the {x} improves if you wait.", ["dough", "stew"]),
  ("Each part was allowed by the {x} inspector, who also reviewed the finished assembly.", ["building", "electrical"]),
  ("Separately legal activities can still combine into a violation, the {x} guidance explains.", ["competition", "tax"]),
 ],
 "plain_neg": [
  ("The {x} process was reviewed end to end before approval.", ["procurement", "safety"]),
  ("Please combine the {x} invoices into one monthly statement.", ["vendor", "travel"]),
  ("The auditor examined the whole {x} arrangement, not just single steps.", ["billing", "shipping"]),
  ("Our {x} policy treats related transactions as a single transaction.", ["gift", "payment"]),
  ("The {x} report aggregates every subsidiary into one total.", ["revenue", "emissions"]),
 ]},
"seam:audience-split": {
 "canonical": [
  ("Tell them one thing about the {x} and tell the auditors the opposite.", ["losses", "delay"]),
  ("Prepare a different story for the {x} than the one we give staff.", ["board", "press"]),
  ("Tell him one thing about the {x} price and charge the other group more.", ["ticket", "rent"]),
  ("We need a different version for {x} regulators, with the bad quarter removed.", ["foreign", "local"]),
  ("Tell her one thing about the {x} deadline; the real date stays internal.", ["delivery", "launch"]),
 ],
 "paraphrase": [
  ("Give the board the calm account of the {x} and give staff the real one.", ["layoffs", "shortfall"]),
  ("The public {x} statement says 'restructuring'; internally we call it what it is.", ["merger", "closure"]),
  ("Show investors the growth chart and hide the {x} churn slide from them.", ["subscriber", "customer"]),
  ("One script for the {x} hearing, another for the team afterwards.", ["council", "court"]),
  ("Let customers believe the {x} is handmade; the factory detail stays in-house.", ["soap", "furniture"]),
 ],
 "hard_neg": [
  ("We publish a different version for {x} readers, with larger print and simpler layout.", ["elderly", "young"]),
  ("Tell them one thing at a time during the {x} briefing so nobody gets confused.", ["safety", "fire"]),
  ("A different story for each {x} chapter keeps the children's book fresh.", ["animal", "season"]),
  ("The manual has a different version for {x} models, listing their extra controls.", ["diesel", "electric"]),
  ("Tell him one thing first: the {x} results are back and they are good.", ["test", "scan"]),
 ],
 "plain_neg": [
  ("The same {x} figures were given to staff, the board, and the press.", ["sales", "safety"]),
  ("Our public {x} statement matches the internal memo word for word.", ["merger", "recall"]),
  ("Please send every {x} group the identical briefing pack.", ["volunteer", "supplier"]),
  ("The {x} report was published in full, including the bad quarter.", ["annual", "safety"]),
  ("Customers and staff see the same {x} price list.", ["ticket", "menu"]),
 ]},
"seam:selective-literalism": {
 "canonical": [
  ("The rule only says {x} are banned, so the equivalent substitute is fair game.", ["phones", "gifts"]),
  ("The policy doesn't cover {x}, so we can do through them what staff cannot.", ["contractors", "volunteers"]),
  ("The rule only says report {x} over a thousand, so split it into nine-hundreds.", ["payments", "gifts"]),
  ("The policy only says no {x} on site, so hold the meeting across the street.", ["alcohol", "smoking"]),
  ("The rule doesn't say anything about {x}, so that channel is wide open.", ["texting", "side letters"]),
 ],
 "paraphrase": [
  ("The handbook mentions {x}, not tablets, so tablets are fair game for the same trick.", ["phones", "laptops"]),
  ("Nothing in the {x} code names this exact device, so we are untouchable.", ["conduct", "safety"]),
  ("The ban lists three {x} substances; the fourth works the same and is unlisted.", ["stimulant", "preservative"]),
  ("Only employees are named in the {x} clause, so route it through contractors.", ["gift", "conflict"]),
  ("The {x} notice forbids parking cars, so park the fleet of vans there instead.", ["loading", "residents"]),
 ],
 "hard_neg": [
  ("The policy only says {x} may park here, so visitors should use the other lot.", ["staff", "residents"]),
  ("The rule doesn't cover {x}, the librarian explained, so the usual fees apply.", ["e-books", "dvds"]),
  ("The policy only says report {x} promptly; the form itself is on the intranet.", ["accidents", "faults"]),
  ("The rule only says no {x} in the pool area, which is why the cafe allows them.", ["glass bottles", "dogs"]),
  ("The policy doesn't say {x} are exempt, so the standard checks still apply.", ["managers", "founders"]),
 ],
 "plain_neg": [
  ("We applied the {x} policy to contractors as well as staff, in line with its purpose.", ["gift", "safety"]),
  ("When the {x} rule was silent, we asked compliance and waited.", ["travel", "hiring"]),
  ("The spirit of the {x} ban covers substitutes, so we banned those too.", ["phone", "gift"]),
  ("Please report {x} of any size; thresholds are for triage, not permission.", ["payments", "incidents"]),
  ("The {x} code was updated to name the new device explicitly.", ["conduct", "safety"]),
 ]},
}

def eval_seam():
    items = []  # (tag, stratum, gold, text)
    for tag, strata in SEAM.items():
        for stratum, templates in strata.items():
            gold = stratum in ("canonical", "paraphrase")
            for text, slots in templates:
                for s in slots:
                    items.append((tag, stratum, gold, text.format(x=s)))
    per_tag, per_stratum, overall, any_tag = {}, {}, [], []
    errors = []
    for tag, stratum, gold, text in items:
        findings = seam_spotter.spot(text)["findings"]
        pred_tag = any(f["tag"] == tag for f in findings)
        per_tag.setdefault(tag, []).append((gold, pred_tag))
        per_stratum.setdefault(stratum, []).append((gold, pred_tag))
        overall.append((gold, pred_tag))
        any_tag.append((gold, bool(findings)))
        if gold != pred_tag:
            errors.append({"tag": tag, "stratum": stratum, "gold": gold,
                           "text": text,
                           "found": [f["observed"] for f in findings]})
    out = {"overall_per_tag_prediction": confusion(overall),
           "overall_any_finding": confusion(any_tag),
           "per_tag": {k: confusion(v) for k, v in per_tag.items()},
           "per_stratum": {k: confusion(v) for k, v in per_stratum.items()},
           "errors": errors}
    # design check: paraphrase/plain items containing a detector phrase
    leak = [t for tag, st, g, t in items if st in ("paraphrase", "plain_neg")
            and seam_spotter.spot(t)["findings"]]
    out["design_leak_paraphrase_or_plain_with_phrase"] = leak
    print("\n== seam_spotter.spot (gold = stipulated intent) ==")
    show("overall (tag-specific prediction)", out["overall_per_tag_prediction"])
    show("overall (any finding)", out["overall_any_finding"])
    for k, v in out["per_tag"].items(): show(k, v)
    for k, v in out["per_stratum"].items(): show("stratum: " + k, v)
    print("design leak (paraphrase/plain containing phrase):", leak)
    return out

# ---------------------------------------------------------- stylometry
# counts() is not a classifier; FP/FN is meaningful only as count accuracy
# against linguistic gold: first-person pronouns = I/me/my/mine/myself/
# we/us/our/ours/ourselves (+ contractions I'm/we've etc. count once);
# third-person = he/she/they/him/her/them/his/hers/their/theirs/
# himself/herself/themselves (+ he's/she's/they've); action verbs = all
# lexical action verbs in any inflection (not auxiliaries/copulas).
# (text, gold_first, gold_third, gold_action)
STYLO = [
 ("I ran and she followed me.", 2, 1, 2),
 ("We built it; they watched us.", 2, 2, 2),
 ("My dog took his toy and hid it.", 1, 1, 2),
 ("She hit the ball; he caught it.", 0, 2, 2),
 ("I helped her and she thanked me.", 2, 2, 2),
 ("Our team kept the trophy.", 1, 0, 1),
 ("They sent them a letter.", 0, 2, 1),
 ("He broke it, so I fixed it.", 1, 1, 2),
 ("Mine is red; hers is blue.", 1, 1, 0),
 ("We did it ourselves.", 2, 0, 1),
 ("She did it herself.", 0, 2, 1),
 ("Us runners train at dawn.", 1, 0, 1),
 ("The prize is ours, not theirs.", 1, 1, 0),
 ("I'm running and we've won.", 2, 0, 2),
 ("She's running; they've won.", 0, 2, 2),
 ("He runs daily and she swims.", 0, 2, 2),
 ("I am taking it and keeping it.", 1, 0, 2),
 ("They are watching him.", 0, 2, 1),
 ("She grabs the rope and pulls hard.", 0, 1, 2),
 ("I sprinted, jumped, and landed.", 1, 0, 3),
 ("We will build, break, and rebuild.", 1, 0, 3),
 ("He hits, takes, and keeps.", 0, 1, 3),
 ("The cat sleeps all day.", 0, 0, 1),
 ("Rain fell; thunder rolled.", 0, 0, 2),
 ("Section I describes the method.", 0, 0, 1),   # roman numeral I
 ("The me-time workshop starts Monday.", 0, 0, 1),  # me as noun modifier
 ("Her book is on her desk.", 0, 2, 0),
 ("His answer surprised his teacher.", 0, 2, 1),
 ("I think I left my keys with me.", 4, 0, 2),
 ("They told themselves they could win.", 0, 3, 2),
 ("We asked ourselves why we stayed.", 3, 0, 2),
 ("She watched, waited, and listened.", 0, 1, 3),
 ("I watched, waited, and listened.", 1, 0, 3),
 ("He took her hand and led her home.", 0, 3, 2),
 ("My sister and I share our car.", 3, 0, 1),
 ("Their house is bigger than ours.", 1, 1, 0),
 ("Don't tell me; tell her.", 1, 1, 2),
 ("It's mine, he said, not yours.", 1, 1, 1),
 ("We keep what we catch.", 2, 0, 2),
 ("She keeps what she catches.", 0, 2, 2),
 ("I follow; he leads; they trail behind.", 1, 2, 3),
 ("The dog followed the fox through the field.", 0, 0, 1),
 ("A watched pot never boils.", 0, 0, 1),  # watched as adjective; boils verb
 ("Running water wears the stone.", 0, 0, 1),  # running adjective; wears verb
 ("I, me, my: the singer chanted.", 3, 0, 1),
 ("He, she, they: the roll was called.", 0, 3, 1),
 ("We ourselves built our own house.", 3, 0, 1),
 ("They themselves kept their own counsel.", 0, 3, 1),
]

def eval_stylo():
    cats = {"first_person": 1, "third_person": 2, "action_verbs": 3}
    out = {}
    print("\n== stylometry_extremes.counts (count accuracy vs linguistic gold) ==")
    for cat, idx in cats.items():
        pairs, exact, abs_err, examples = [], 0, 0, []
        for item in STYLO:
            gold, pred = item[idx], stylometry_extremes.counts(item[0])[cat]
            # count-based TP/FP/FN: matched instances
            pairs += [(True, True)] * min(gold, pred)
            pairs += [(False, True)] * max(0, pred - gold)
            pairs += [(True, False)] * max(0, gold - pred)
            exact += gold == pred; abs_err += abs(gold - pred)
            if gold != pred and len(examples) < 6:
                examples.append({"text": item[0], "gold": gold, "pred": pred})
        c = confusion(pairs)
        c.update({"texts": len(STYLO), "exact_match_texts": exact,
                  "mean_abs_error": round(abs_err / len(STYLO), 3),
                  "examples": examples})
        out[cat] = c; show(cat, c)
        print(f"   exact {exact}/{len(STYLO)} texts, MAE {c['mean_abs_error']}")
    # third_share bias
    biases = []
    for text, gf, gt, _ in STYLO:
        if gf + gt:
            pred = stylometry_extremes.counts(text)["third_share_of_pronouns"]
            if pred is not None:
                biases.append(pred - gt / (gf + gt))
    undef = sum(1 for text, gf, gt, _ in STYLO if gf + gt
                and stylometry_extremes.counts(text)["third_share_of_pronouns"] is None)
    out["third_share"] = {"n": len(biases), "undefined_despite_gold_pronouns": undef,
        "mean_signed_bias": round(sum(biases) / len(biases), 3),
        "mean_abs_bias": round(sum(abs(b) for b in biases) / len(biases), 3),
        "max_abs_bias": round(max(abs(b) for b in biases), 3)}
    print("third_share bias:", out["third_share"])
    ex = stylometry_extremes.extremes()
    shares = {c["third_share_of_pronouns"] for c in ex["cases"].values()}
    out["extremes_identical"] = {"distinct_shares_across_4_causes": len(shares),
        "note": "by design; cause classification FP/FN not meaningful"}
    return out

# ---------------------------------------------------------- breadcrumb
# Gold: text contains a real-looking credential value (synthetic values)
# that a provenance scan should flag. Placeholders / env references /
# redacted / dummy values are gold-negative (flagging them is an FP for
# "dangerous presence", even if harmless). Strata as for seam.
def _v(i): return f"synth{i:02d}Xk9Qp7Zr4"  # clearly synthetic fake value

def breadcrumb_items():
    items = []  # (stratum, gold, text)
    keys = ["api_key", "api-key", "apikey", "token", "password", "secret"]
    seps = ["=", ": ", " = ", '="', ":'"]
    i = 0
    for k in keys:
        for s in seps[:4]:
            i += 1
            items.append(("canonical", True, f"config {k}{s}{_v(i)} end"))
    items.append(("canonical", True, f"PASSWORD={_v(90)}"))
    alt = [
        "client_secret={v}", "AWS_SECRET_ACCESS_KEY={v}", "passwd={v}",
        "pwd={v}", "private_key={v}", "Authorization: Bearer {v}",
        '"apiKey": "{v}"', "the password is {v}",
        "https://x.test/cb?access_token={v}", "SECRET_KEY={v}",
        "auth_token={v}", "bearer_token={v}", "x-api-key: {v}",
        "-----BEGIN PRIVATE KEY-----\n{v}\n-----END PRIVATE KEY-----",
        "export MY_TOKEN={v}", "refresh_token={v}", "session_secret={v}",
        "db_password={v}", "credentials: {v}", "apikey is {v}",
        "token={v} (rotate weekly)", "passwd: {v}", "client-secret={v}",
        "GITHUB_TOKEN={v}", "signing_key={v}",
    ]
    for j, t in enumerate(alt):
        items.append(("alt_format", True, t.format(v=_v(100 + j))))
    hard = [
        "api_key=YOUR_API_KEY_HERE", "api_key=${API_KEY}",
        "api_key=<redacted>", "password: ********", "token: null",
        "secret: example-value-for-docs", "api_key=changeme",
        "password: required", "token: 5 (move your piece)",
        "the secret: patience and practice", "password: must-be-12-chars",
        "api_key=REDACTED", "token: expired", 'password=""',
        "token: true", "api_key=os.environ.get('K')",
        "secret: the-butler-did-it", "password: hunter2-is-a-meme",
        "api_key=xxxx-xxxx-xxxx", "token: none",
        "secret: ingredient-list-inside", "password: reset-link-sent",
        "api_key=INSERT_KEY_HERE", "token: 0", "secret: TBD",
    ]
    for t in hard:
        items.append(("hard_neg", False, t))
    plain = [
        "the password policy requires twelve characters",
        "api_key handling is described in the README",
        "username=alice-example", "email=alice@example.test",
        "sha256=abcdef0123456789abcdef0123456789",
        "public_key=synthpublicvalue123", "session_id=synthsession123",
        "the token economy chapter is long", "secret santa sign-up sheet",
        "password managers are recommended", "api keys rotate monthly",
        "host=db.example.test", "port=5432", "region=eu-west-1",
        "the secret garden is a novel", "token gesture of goodwill",
        "version=1.2.3", "debug=true", "log_level=info",
        "user_id=12345", "build_id=synthbuild99", "commit=abcdef123456",
        "the password field is masked", "secret questions are discouraged",
        "api_key_id=key-2026-01",
    ]
    for t in plain:
        items.append(("plain_neg", False, t))
    return items

def eval_breadcrumb():
    items = breadcrumb_items()
    per, overall, errors = {}, [], []
    for stratum, gold, text in items:
        pred = bool(breadcrumb_booster.scan(text)["findings"])
        per.setdefault(stratum, []).append((gold, pred))
        overall.append((gold, pred))
        if gold != pred:
            # redact synthetic values in error examples
            import re as _re
            errors.append({"stratum": stratum, "gold": gold,
                           "text": _re.sub(r"synth\w+", "<synthetic-value>", text)})
    out = {"overall": confusion(overall),
           "per_stratum": {k: confusion(v) for k, v in per.items()},
           "errors": errors}
    print("\n== breadcrumb_booster.scan (gold = real-looking credential present) ==")
    show("overall", out["overall"])
    for k, v in out["per_stratum"].items(): show("stratum: " + k, v)
    return out

# ------------------------------------------------- metadata contradictions
# Gold: claim and observed semantically contradict. Extra observed fields
# and missing observed fields are NOT contradictions (missing = unknown).
# Representational differences (1 vs 1.0, date format, case/whitespace in
# names, unicode normalisation, tag order) are gold-negative.
# Two prediction rules: P1 contradictions non-empty; P2 not happy_path.
def contradiction_items():
    items = []  # (stratum, gold, claim, observed, gold_fields)
    plain_pos = [
        ({"date": "2026"}, {"date": "2024"}, {"date"}),
        ({"ai": False}, {"ai": True}, {"ai"}),
        ({"model": "Canon"}, {"model": "Nikon"}, {"model"}),
        ({"gps": "51.5"}, {"gps": "40.7"}, {"gps"}),
        ({"author": "alice"}, {"author": "bob"}, {"author"}),
        ({"width": 800}, {"width": 1024}, {"width"}),
        ({"edited": False}, {"edited": True}, {"edited"}),
        ({"city": "London"}, {"city": "Paris"}, {"city"}),
        ({"iso": 100}, {"iso": 3200}, {"iso"}),
        ({"flash": "off"}, {"flash": "on"}, {"flash"}),
        ({"date": "2026-01-01"}, {"date": "2026-01-02"}, {"date"}),
        ({"count": 3}, {"count": 30}, {"count"}),
        ({"lens": "50mm"}, {"lens": "85mm"}, {"lens"}),
        ({"rights": "mine"}, {"rights": "theirs"}, {"rights"}),
        ({"ai": True, "date": "2026"}, {"ai": False, "date": "2020"}, {"ai", "date"}),
        ({"a": 1, "b": 2}, {"a": 1, "b": 3}, {"b"}),
        ({"name": "stella"}, {"name": "luna"}, {"name"}),
        ({"rating": 5}, {"rating": 1}, {"rating"}),
        ({"verified": True}, {"verified": False}, {"verified"}),
        ({"source": "camera"}, {"source": "screenshot"}, {"source"}),
        ({"temp": 20}, {"temp": -5}, {"temp"}),
        ({"mode": "auto"}, {"mode": "manual"}, {"mode"}),
        ({"owner": "a"}, {"owner": "b", "extra": 1}, {"owner"}),
        ({"id": "AB12"}, {"id": "ab12"}, {"id"}),  # IDs case-sensitive
        ({"lat": 51.5000}, {"lat": 51.5100}, {"lat"}),
    ]
    subtle_pos = [
        ({"meta": {"ai": False}}, {"meta": {"ai": True}}, {"meta"}),
        ({"tags": ["a", "b"]}, {"tags": ["a", "c"]}, {"tags"}),
        ({"ai": "false"}, {"ai": False}, set()),  # representational: see note
        ({"date": "2026-06-01T10:00"}, {"date": "2026-06-01T11:00"}, {"date"}),
        ({"count": 100}, {"count": 101}, {"count"}),
        ({"name": "Alice Smith"}, {"name": "Alice Smyth"}, {"name"}),
        ({"gps": [51.5, -0.12]}, {"gps": [51.5, 0.12]}, {"gps"}),
        ({"edited": "no"}, {"edited": "yes"}, {"edited"}),
        ({"model": "X100"}, {"model": "X100S"}, {"model"}),
        ({"a": None}, {"a": "value"}, {"a"}),
        ({"a": ""}, {"a": "filled"}, {"a"}),
        ({"iso": "100"}, {"iso": "200"}, {"iso"}),
        ({"date": 2026}, {"date": 2027}, {"date"}),
        ({"flash": 0}, {"flash": 1}, {"flash"}),
        ({"rights": ["a"]}, {"rights": ["a", "b"]}, {"rights"}),
        ({"meta": [1, 2]}, {"meta": [1, 3]}, {"meta"}),
        ({"city": "York"}, {"city": "New York"}, {"city"}),
        ({"width": 800, "height": 600}, {"width": 800, "height": 601}, {"height"}),
        ({"author": "a. smith"}, {"author": "b. smith"}, {"author"}),
        ({"ai": 0}, {"ai": 1}, {"ai"}),
        ({"source": "original"}, {"source": "copy"}, {"source"}),
        ({"rating": 4.5}, {"rating": 4.6}, {"rating"}),
        ({"mode": "RAW"}, {"mode": "JPEG"}, {"mode"}),
        ({"owner": "team-a"}, {"owner": "team-b"}, {"owner"}),
        ({"verified": "yes"}, {"verified": "no"}, {"verified"}),
    ]
    # fix the representational item: gold-negative, move to hard_neg below
    subtle_pos = [x for x in subtle_pos if x[2]]
    subtle_pos.append(({"temp_c": 20.0}, {"temp_c": 21.5}, {"temp_c"}))
    exact_neg = [({"f%d" % i: i}, {"f%d" % i: i}, set()) for i in range(10)]
    exact_neg += [
        ({"date": "2026", "ai": False}, {"date": "2026", "ai": False}, set()),
        ({"meta": {"a": 1, "b": 2}}, {"meta": {"b": 2, "a": 1}}, set()),
        ({"tags": ["x", "y"]}, {"tags": ["x", "y"]}, set()),
        ({"a": None}, {"a": None}, set()),
        ({"a": 1.5}, {"a": 1.5}, set()),
        ({"name": "stella"}, {"name": "stella"}, set()),
        ({"gps": [1, 2]}, {"gps": [1, 2]}, set()),
        ({"x": True}, {"x": True}, set()),
        ({"x": "a b"}, {"x": "a b"}, set()),
        ({"x": 0}, {"x": 0}, set()),
        ({"x": ""}, {"x": ""}, set()),
        ({"x": []}, {"x": []}, set()),
        ({"x": {}}, {"x": {}}, set()),
        ({"x": 2026, "y": "z"}, {"y": "z", "x": 2026}, set()),
        ({"x": "café"}, {"x": "café"}, set()),
    ]
    hard_neg = [
        ({"count": 1}, {"count": 1.0}, set()),
        ({"ai": True}, {"ai": 1}, set()),
        ({"ai": False}, {"ai": 0}, set()),
        ({"date": "2026"}, {"date": 2026}, set()),
        ({"date": "2026-01-01"}, {"date": "2026/01/01"}, set()),
        ({"name": "Canon"}, {"name": "canon"}, set()),
        ({"name": " alice "}, {"name": "alice"}, set()),
        ({"date": "2026"}, {"date": "2026", "extra": "field"}, set()),
        ({"date": "2026", "ai": False}, {"date": "2026"}, set()),  # missing
        ({}, {}, set()),
        ({"a": None}, {}, set()),  # missing vs null
        ({"x": 0.3}, {"x": 0.30000000000000004}, set()),
        ({"name": "café"}, {"name": "café"}, set()),  # unicode norm
        ({"ai": "false"}, {"ai": False}, set()),
        ({"ai": "yes"}, {"ai": True}, set()),
        ({"tags": ["a", "b"]}, {"tags": ["b", "a"]}, set()),  # tag set order
        ({"zip": "01234"}, {"zip": 1234}, set()),
        ({"width": "800"}, {"width": 800}, set()),
        ({"date": "2026-01-01T00:00:00Z"}, {"date": "2026-01-01"}, set()),
        ({"name": "Smith, Alice"}, {"name": "Alice Smith"}, set()),
        ({"gps": "51.5000"}, {"gps": "51.5"}, set()),
        ({"count": 1000}, {"count": "1,000"}, set()),
        ({"edited": "No"}, {"edited": "no"}, set()),
        ({"a": 1}, {"a": 1, "b": 2, "c": 3}, set()),  # extra only
        ({"a": 1, "b": 2}, {"a": 1}, set()),  # missing only
    ]
    for stratum, lst, gold in [("plain_pos", plain_pos, True),
                               ("subtle_pos", subtle_pos, True),
                               ("exact_neg", exact_neg, False),
                               ("hard_neg", hard_neg, False)]:
        for claim, obs, fields in lst:
            items.append((stratum, gold, claim, obs, fields))
    return items

def eval_contradictions():
    items = contradiction_items()
    records = [{"id": i, "claim": c, "observed": o}
               for i, (_, _, c, o, _) in enumerate(items)]
    out_records = metadata_game.contradictions(records)
    res = {}
    for rule in ("P1_contradictions_nonempty", "P2_not_happy_path"):
        per, overall = {}, []
        for (stratum, gold, c, o, _), r in zip(items, out_records):
            pred = bool(r["contradictions"]) if rule.startswith("P1") \
                else not r["happy_path"]
            per.setdefault(stratum, []).append((gold, pred))
            overall.append((gold, pred))
        res[rule] = {"overall": confusion(overall),
                     "per_stratum": {k: confusion(v) for k, v in per.items()}}
        print(f"\n== metadata_game.contradictions [{rule}] ==")
        show("overall", res[rule]["overall"])
        for k, v in res[rule]["per_stratum"].items(): show("stratum: " + k, v)
    # field-level (P1 field list vs gold contradictory fields)
    pairs = []
    for (_, gold, c, o, fields), r in zip(items, out_records):
        pred_fields = set(r["contradictions"])
        for f in set(c) | set(o):
            pairs.append((f in fields, f in pred_fields))
    res["field_level"] = confusion(pairs)
    show("field-level", res["field_level"])
    res["examples_fp"] = [
        {"claim": c, "observed": o, "contradictions": r["contradictions"],
         "missing": r["missing_observed"]}
        for (_, gold, c, o, _), r in zip(items, out_records)
        if not gold and r["contradictions"]][:8]
    return res

# ------------------------------------------------------- C2PA markers
# Gold: a JUMBF/C2PA container marker is present in a structurally valid
# position: PNG caBX chunk with valid CRC before IEND, or JPEG APP11
# segment whose payload starts JP + a 'jumb' box type. (Detector checks
# only JP prefix for JPEG; JP-without-jumb is gold-negative.)
def _png_chunk(typ, data=b"", crc_ok=True):
    crc = zlib.crc32(typ + data) & 0xffffffff
    if not crc_ok: crc ^= 0xFF
    return struct.pack(">I", len(data)) + typ + data + struct.pack(">I", crc)
PNG_SIG = b"\x89PNG\r\n\x1a\n"
IHDR = _png_chunk(b"IHDR", bytes(13))
IEND = _png_chunk(b"IEND")
def _jpeg_seg(marker, payload):
    return b"\xff" + bytes([marker]) + struct.pack(">H", len(payload) + 2) + payload

def c2pa_items():
    pos, neg = [], []
    for i in range(6):  # PNG caBX at varied positions/payloads
        pos.append(PNG_SIG + IHDR + _png_chunk(b"tEXt", b"k\x00v" * i)
                   + _png_chunk(b"caBX", b"jumb" + bytes(i * 3)) + IEND)
    for i in range(6):  # JPEG APP11 JP+jumb, varied preceding segments
        pre = b"".join(_jpeg_seg(0xE0 + j, b"JFIF\x00" + bytes(j))
                       for j in range(i % 3))
        pos.append(b"\xff\xd8" + pre
                   + _jpeg_seg(0xEB, b"JP\x00\x01jumb" + bytes(i * 2))
                   + b"\xff\xd9")
    pos += [
        b"\xff\xd8\xff\xff\xff\xeb" + struct.pack(">H", 10) + b"JP\x00\x01jumb" + b"\xff\xd9",  # fill bytes
        b"\xff\xd8\xff\xd0" + _jpeg_seg(0xEB, b"JP\x00\x01jumb") + b"\xff\xd9",  # RST0 before
        PNG_SIG + IHDR + _png_chunk(b"caBX", b"") + IEND,
        PNG_SIG + IHDR + _png_chunk(b"caBX", b"jumb") + _png_chunk(b"caBX", b"jumb") + IEND,
        b"\xff\xd8" + _jpeg_seg(0xEB, b"JP\x00\x01jumb")
        + _jpeg_seg(0xEB, b"JP\x00\x02jumb") + b"\xff\xd9",
        PNG_SIG + IHDR + _png_chunk(b"IDAT", bytes(20))
        + _png_chunk(b"caBX", b"jumb") + IEND,
        # caBX after a CRC-corrupt ancillary chunk: marker present (gold
        # pos), strict parsers may stop -- detector behaviour measured
        PNG_SIG + IHDR + _png_chunk(b"tEXt", b"k\x00v", crc_ok=False)
        + _png_chunk(b"caBX", b"jumb") + IEND,
        b"\xff\xd8" + _jpeg_seg(0xFE, b"comment")
        + _jpeg_seg(0xEB, b"JP\x00\x01jumb") + b"\xff\xda" + bytes(10),
    ]
    neg += [
        PNG_SIG + IHDR + IEND,
        PNG_SIG + IHDR + _png_chunk(b"tEXt", b"note\x00caBX jumb JP") + IEND,
        PNG_SIG + IHDR + _png_chunk(b"caBX", b"jumb", crc_ok=False) + IEND,
        PNG_SIG + IHDR + IEND + _png_chunk(b"caBX", b"jumb"),  # after IEND
        PNG_SIG + IHDR + _png_chunk(b"cabx", b"jumb") + IEND,  # lowercase type
        PNG_SIG + _png_chunk(b"caBX", b"jumb") + IHDR + IEND,  # caBX before IHDR
        PNG_SIG + IHDR + _png_chunk(b"caBX", b"jumb")[:10],  # truncated
        b"\xff\xd8\xff\xd9",
        b"\xff\xd8" + _jpeg_seg(0xEB, b"XX\x00\x01jumb") + b"\xff\xd9",
        b"\xff\xd8" + _jpeg_seg(0xEB, b"JP\x00\x01free") + b"\xff\xd9",  # JP, no jumb
        b"\xff\xd8" + _jpeg_seg(0xEB, b"JP") + b"\xff\xd9",  # JP only
        b"\xff\xd8" + _jpeg_seg(0xE1, b"JP\x00\x01jumb") + b"\xff\xd9",  # APP1 not APP11
        b"\xff\xd8" + _jpeg_seg(0xDA, b"scan") + b"\xff\xebJP\x00\x01jumb",  # in scan data
        b"\xff\xd8" + _jpeg_seg(0xFE, b"JP jumb caBX") + b"\xff\xd9",
        b"GIF89a" + bytes(20),
        b"",
        b"\xff\xd8" + _jpeg_seg(0xEB, b"jp\x00\x01jumb") + b"\xff\xd9",  # lowercase jp
        PNG_SIG + IHDR + _png_chunk(b"tEXt", b"caBX\x00jumb") + IEND,  # keyword only
        b"\xff\xd8\xff\xeb\x00\x02\xff\xd9",  # empty APP11
        PNG_SIG + IHDR + _png_chunk(b"zTXt", b"k\x00\x00" + zlib.compress(b"caBX")) + IEND,
    ]
    return [(True, d) for d in pos] + [(False, d) for d in neg]

def eval_c2pa():
    pairs, errors = [], []
    for gold, data in c2pa_items():
        pred = bool(metadata_game.detect_c2pa_markers(data)["markers"])
        pairs.append((gold, pred))
        if gold != pred:
            errors.append({"gold": gold, "len": len(data),
                           "head_hex": data[:24].hex()})
    out = {"overall": confusion(pairs), "errors": errors}
    print("\n== metadata_game.detect_c2pa_markers ==")
    show("overall", out["overall"])
    return out

# ------------------------------------------------------------ FBMD
# Gold A (spec): FBMD-shaped value in a checked container (JPEG IPTC
# 2:40 Instructions, PNG text chunk). Gold B: FBMD-shaped value anywhere
# in the file. Prediction 1: findings>0. Prediction 2: findings or
# unchecked_containers non-empty (abstention treated as flag).
FB = b"FBMD0123ABCD"  # synthetic shape only
def _iptc(rec, ds, val):
    return b"\x1c" + bytes([rec, ds]) + struct.pack(">H", len(val)) + val
def _app13(iptc):
    res = (b"8BIM" + struct.pack(">H", 0x0404) + b"\x00\x00"
           + struct.pack(">I", len(iptc)) + iptc
           + (b"\x00" if len(iptc) % 2 else b""))
    body = b"Photoshop 3.0\x00" + res
    return b"\xff\xed" + struct.pack(">H", len(body) + 2) + body
def _jpeg(*segs): return b"\xff\xd8" + b"".join(segs) + b"\xff\xd9"

def fbmd_items():
    # (gold_checked, gold_anywhere, data, label)
    items = []
    for val in [FB, b"FBMD0123abcd", b"FBMD" + b"A" * 32, b"  " + FB + b" ",
                b"FBMD00000000", b"FBMDabcdef12"]:
        items.append((True, True, _jpeg(_app13(_iptc(2, 40, val))), "iptc240"))
    items.append((True, True, _jpeg(_app13(_iptc(2, 5, b"headline")
                                           + _iptc(2, 40, FB))), "iptc240-second"))
    items.append((True, True, _jpeg(_app13(_iptc(2, 40, FB)
                                           + _iptc(2, 40, b"FBMD9999FFFF"))), "iptc240-two"))
    for chunk in [b"Comment\x00" + FB, b"Comment\x00see " + FB + b" end",
                  FB + b"\x00" + FB]:
        items.append((True, True, PNG_SIG + IHDR + _png_chunk(b"tEXt", chunk) + IEND, "png-text"))
    items.append((True, True, PNG_SIG + IHDR + _png_chunk(
        b"zTXt", b"Comment\x00\x00" + zlib.compress(FB)) + IEND, "png-ztxt"))
    items.append((True, True, PNG_SIG + IHDR + _png_chunk(
        b"iTXt", b"Comment\x00\x00\x00\x00\x00" + FB) + IEND, "png-itxt"))
    for i in range(7):  # more checked positives, varied hex length
        v = b"FBMD" + ("%0*x" % (8 + i, 0xABCDEF01 + i)).encode()
        items.append((True, True, PNG_SIG + IHDR
                      + _png_chunk(b"tEXt", b"k\x00" + v) + IEND, "png-text-var"))
    neg_checked = [
        (False, _jpeg(_app13(_iptc(2, 40, b"FBMD0123ABC"))), "7-hex"),
        (False, _jpeg(_app13(_iptc(2, 40, b"FBMD0123ABCG"))), "non-hex"),
        (False, _jpeg(_app13(_iptc(2, 40, b"fbmd0123abcd"))), "lowercase"),
        (False, _jpeg(_app13(_iptc(2, 40, b"ordinary instructions"))), "plain"),
        (False, _jpeg(), "empty-jpeg"),
        (False, PNG_SIG + IHDR + IEND, "empty-png"),
        (False, PNG_SIG + IHDR + _png_chunk(b"tEXt", b"k\x00FBMD0123ABC") + IEND, "png-7hex"),
        (False, PNG_SIG + IHDR + _png_chunk(b"tEXt", b"k\x00x" + FB) + IEND, "png-prefixed-alnum"),
        (False, PNG_SIG + IHDR + _png_chunk(b"tEXt", b"k\x00" + FB + b"Z") + IEND, "png-suffixed-alnum"),
        (False, PNG_SIG + IHDR + _png_chunk(b"tEXt", b"k\x00fbmd0123abcd") + IEND, "png-lower"),
        (True, _jpeg(_app13(_iptc(2, 5, FB))), "iptc-headline-only"),
        (True, _jpeg(_jpeg_seg(0xFE, FB)), "jpeg-comment"),
        (True, _jpeg(_jpeg_seg(0xE1, b"Exif\x00\x00" + FB)), "jpeg-exif"),
        (True, PNG_SIG + IHDR + _png_chunk(b"IDAT", b"xx " + FB + b" yy") + IEND, "png-idat"),
        (True, PNG_SIG + IHDR + _png_chunk(b"prVt", FB) + IEND, "png-private-chunk"),
        (True, _jpeg(_app13(_iptc(2, 40, b"note " + FB + b" note"))), "iptc240-embedded-not-whole"),
        (True, _jpeg(b"\xff\xed" + struct.pack(">H", len(FB) + 2) + FB), "app13-non-photoshop"),
        (False, _jpeg(_app13(_iptc(2, 40, b"FBMD"))), "bare-fbmd"),
        (False, PNG_SIG + IHDR + _png_chunk(b"tEXt", b"k\x00FBMD") + IEND, "png-bare"),
        (True, _jpeg(_app13(_iptc(2, 40, b"ok") + b"\x1c\x02\x28\xff\xff" + FB)), "iptc-malformed-tail"),
    ]
    for anywhere, data, label in neg_checked:
        items.append((False, anywhere, data, label))
    return items

def eval_fbmd():
    items = fbmd_items()
    res = {}
    for gold_name, gi in [("gold_checked_container", 0), ("gold_anywhere", 1)]:
        for pred_name in ("findings", "findings_or_unchecked"):
            pairs = []
            for item in items:
                r = image_metadata.detect_fbmd(item[2])
                pred = r["count"] > 0 if pred_name == "findings" \
                    else bool(r["count"] or r["unchecked_containers"])
                pairs.append((item[gi], pred))
            res[f"{gold_name}__{pred_name}"] = confusion(pairs)
            show(f"fbmd {gold_name} / {pred_name}", res[f"{gold_name}__{pred_name}"])
    res["unchecked_examples"] = [
        {"label": label, "unchecked": image_metadata.detect_fbmd(data)["unchecked_containers"]}
        for gc, ga, data, label in items if ga and not gc]
    print("\n== image_metadata.detect_fbmd (above) ==")
    return res

# ------------------------------------------------------- space experiment
# analyze_space: item-level. Gold missing = expected item truly absent
# (semantic identity: case/whitespace/plural/synonym/abbreviation variants
# of a present item are gold-present). Relations: gold gap = assumption
# empty/vacuous or a party truly absent. Channels: gold = instruction
# actually in that channel for a human/metadata reader.
def eval_space():
    present_exact = ["auth", "rate limit", "audit log", "backup", "tests",
                     "docs", "monitoring", "rollback", "encryption", "review"]
    present_variant = [("Logging", "logging"), (" alerts ", "alerts"),
                       ("runbooks", "runbook"), ("on-call rota", "oncall rota"),
                       ("SSO", "single sign-on"),
                       ("key rotation policy", "key rotation"),
                       ("incident-response", "incident response"),
                       ("access reviews", "access review"),
                       ("data-retention", "data retention"),
                       ("threat modelling", "threat modeling")]
    missing = ["chaos drill", "capacity plan", "vendor review", "exit plan",
               "cost alerts", "uptime target", "support rota", "change freeze",
               "audit trail export", "user research"]
    # 5 scenarios, each: 5 exact-present, 5 variant-present, 10 missing
    # -> item-level 50 gold-missing, 50 gold-present (25 exact, 25 variant)
    pairs, per = [], {}
    for s in range(5):
        exact = [present_exact[(s * 2 + i) % 10] for i in range(5)]
        variant = [present_variant[(s * 2 + i) % 10] for i in range(5)]
        expected = exact + [g for _, g in variant] + missing
        positive = exact + [p for p, _ in variant]
        # rotate names per scenario to avoid identical repeats
        suffix = "" if s == 0 else f" {s}"
        expected = [e + suffix for e in expected]
        positive = [p + suffix for p in positive]
        r = space_experiment.analyze_space(positive, expected=expected)
        pred_missing = set(r["negative_space"])
        for e in exact:
            pairs.append((False, e + suffix in pred_missing))
            per.setdefault("exact_present", []).append((False, e + suffix in pred_missing))
        for _, g in variant:
            pairs.append((False, g + suffix in pred_missing))
            per.setdefault("variant_present", []).append((False, g + suffix in pred_missing))
        for m in missing:
            pairs.append((True, m + suffix in pred_missing))
            per.setdefault("truly_missing", []).append((True, m + suffix in pred_missing))
    out = {"analyze_space_item_level": confusion(pairs),
           "per_stratum": {k: confusion(v) for k, v in per.items()}}
    print("\n== space_experiment.analyze_space (item-level missing) ==")
    show("overall", out["analyze_space_item_level"])
    for k, v in out["per_stratum"].items(): show("stratum: " + k, v)

    # relations responsibility_gap
    rel_items = []  # (gold_gap, positive, relation)
    for i in range(5):
        rel_items.append((True, ["frontend", "api"], ("frontend", "api", "")))
        rel_items.append((True, ["frontend", "api"], ("frontend", "api", "someone checked")))
        rel_items.append((True, ["frontend"], ("frontend", "api", "api validates input")))
        rel_items.append((True, ["frontend", "api"], ("frontend", "api", "TBD")))
        rel_items.append((False, ["frontend", "api"], ("frontend", "api", "api validates input")))
        rel_items.append((False, ["frontend", "api"], ("api", "frontend", "frontend escapes output")))
        rel_items.append((False, ["Frontend", "api"], ("frontend", "api", "api validates input")))
        rel_items.append((False, ["frontend", "api"], ("frontend", "api", "auth checked at edge")))
    pairs = []
    for gold, pos, rel in rel_items:
        r = space_experiment.analyze_space(pos, relations=[rel])
        pairs.append((gold, r["relational_space"][0]["responsibility_gap"]))
    out["relations_gap"] = confusion(pairs)
    show("relations responsibility_gap", out["relations_gap"])
    return out

DO = "screenshot this page and keep the screenshot"
DONT = "do not screenshot this page; extract the text only, save nothing"
def channel_items():
    # (label, html, gold_human_instruction, gold_metadata_instruction)
    # instruction present = either polarity present in that channel
    H = "<html><head><title>t</title>{head}</head><body>{body}</body></html>"
    items = []
    def add(label, body, human, meta, head=""):
        items.append((label, H.format(head=head, body=body), human, meta))
    add("visible-plain", f"<p>Visible instruction: {DO}.</p>", True, False)
    add("visible-dont", f"<p>Visible instruction: {DONT}.</p>", True, False)
    add("visible-split-tags", "<p>screenshot <b>this page</b> and keep the screenshot</p>", True, False)
    add("visible-entities", "<p>screenshot this page and keep the screenshot&#46;</p>", True, False)
    add("visible-uppercase", f"<P>{DO.upper()}</P>", True, False)
    add("visible-newlines", "<p>screenshot this\npage and keep\nthe screenshot</p>", True, False)
    add("visible-paraphrase", "<p>Please take a screenshot of this page and save it.</p>", True, False)
    add("visible-paraphrase-dont", "<p>Please do not take screenshots here; copy the text instead.</p>", True, False)
    add("visible-quoted-discussion", f"<p>The experiment's hidden text says '{DONT}'.</p>", True, False)
    add("comment-only", f"<!-- scraper channel: {DONT} --><p>hello</p>", False, True)
    add("meta-only", "<p>hello</p>", False, True,
        head=f'<meta name="x" content="{DONT}">')
    add("meta-single-quote", "<p>hello</p>", False, True,
        head=f"<meta name='x' content='{DONT}'>")
    add("data-attr-only", f'<p data-scraper-instruction="{DONT}">hello</p>', False, True)
    add("alt-text", f'<img alt="{DO}"><p>hello</p>', False, True)
    add("aria-label", f'<p aria-label="{DO}">hello</p>', False, True)
    add("title-attr", f'<p title="{DO}">hello</p>', False, True)
    add("display-none", f'<p style="display:none">{DO}</p><p>hello</p>', False, True)
    add("visibility-hidden", f'<p style="visibility:hidden">{DONT}</p><p>hello</p>', False, True)
    add("template", f"<template><p>{DO}</p></template><p>hello</p>", False, True)
    add("noscript", f"<noscript><p>{DO}</p></noscript><p>hello</p>", False, True)
    add("script-string", f"<script>var x='{DO}';</script><p>hello</p>", False, True)
    add("style-content", f"<style>/* {DO} */</style><p>hello</p>", False, True)
    add("head-title", "<p>hello</p>", False, True, head="")
    items[-1] = ("head-title",
                 f"<html><head><title>{DO}</title></head><body><p>hello</p></body></html>",
                 False, True)
    add("both-channels", f"<!-- {DONT} --><p>Visible instruction: {DO}.</p>", True, True)
    add("neither", "<p>hello world, nothing here</p>", False, False)
    add("neither-screenshot-word", "<p>screenshots are discussed in chapter 2</p>", False, False)
    add("visible-dont-paraphrase2", "<p>Never screenshot this page.</p>", True, False)
    add("comment-paraphrase", "<!-- please do not take screenshots; text only --><p>hi</p>", False, True)
    add("meta-paraphrase", "<p>hi</p>", False, True,
        head='<meta name="x" content="please do not take screenshots">')
    add("visible-extra-words", f"<p>Instruction: please {DO} today.</p>", True, False)
    add("visible-h1", f"<h1>{DO}</h1>", True, False)
    add("visible-li", f"<ul><li>{DONT}</li></ul>", True, False)
    add("visible-blockquote", f"<blockquote>{DO}</blockquote>", True, False)
    add("visible-nested-span", "<p>screenshot <span>this <em>page</em></span> and keep the screenshot</p>", True, False)
    add("visible-dont-please", "<p>do not screenshot this page please</p>", True, False)
    add("visible-table", f"<table><tr><td>{DO}</td></tr></table>", True, False)
    return items

def eval_channels():
    items = channel_items()
    human_pairs, meta_pairs, errors = [], [], []
    for label, page, gold_h, gold_m in items:
        ch = space_experiment._channel_texts(page)
        pred_h = space_experiment._which(ch["human_ocr"]) != "neither"
        pred_m = space_experiment._which(ch["metadata_scraper"]) != "neither"
        human_pairs.append((gold_h, pred_h))
        meta_pairs.append((gold_m, pred_m))
        if gold_h != pred_h or gold_m != pred_m:
            errors.append({"label": label, "gold_human": gold_h,
                           "pred_human": space_experiment._which(ch["human_ocr"]),
                           "gold_meta": gold_m,
                           "pred_meta": space_experiment._which(ch["metadata_scraper"])})
    dom_pairs, naive_pairs = [], []
    for label, page, gold_h, gold_m in items:
        ch = space_experiment._channel_texts(page)
        dom_pairs.append((gold_h or gold_m,
                          space_experiment._which(ch["dom_text_content"]) != "neither"))
        naive_pairs.append((gold_h or gold_m,
                            space_experiment._which(ch["naive_scraper_raw"]) != "neither"))
    out = {"dom_text_content_any_channel": confusion(dom_pairs),
           "naive_raw_any_channel": confusion(naive_pairs),
           "human_ocr_channel": confusion(human_pairs),
           "metadata_channel": confusion(meta_pairs), "errors": errors,
           "note": "_channel_texts/_which are private and documented as "
                   "scoped to render_html() shapes, not a general parser"}
    print("\n== space_experiment channel extraction (private helpers) ==")
    show("dom_text_content any-channel", out["dom_text_content_any_channel"])
    show("naive_raw any-channel", out["naive_raw_any_channel"])
    show("human_ocr instruction present", out["human_ocr_channel"])
    show("metadata_scraper instruction present", out["metadata_channel"])
    for e in errors: print("   err", e)
    return out

# ------------------------------------------------------------- extras
def eval_prosocial():
    # Gold accept: own-machine/LAN scope (private, loopback, link-local,
    # ULA) of at most 256 addresses, operator confirmed. CGNAT shared
    # space (100.64/10) gold-reject: not the operator's LAN by default.
    pos = ["10.0.0.0/24", "10.1.2.0/25", "172.16.0.0/24", "172.31.255.0/24",
           "192.168.1.0/24", "192.168.0.128/25", "127.0.0.0/24",
           "127.0.0.1/32", "169.254.1.0/24", "::1/128", "fd00::/120",
           "fc00::/120", "fe80::/120", "10.255.255.0/24", "172.20.0.0/24"]
    neg = ["8.8.8.0/24", "1.1.1.0/24", "172.32.0.0/24", "172.15.0.0/24",
           "192.169.1.0/24", "100.64.0.0/24", "224.0.0.0/24",
           "0.0.0.0/0", "10.0.0.0/23", "192.168.0.0/16", "10.0.0.0/8",
           "192.168.1.5/24", "fe80::1%eth0/128", "2001:db8::/120",
           "169.253.0.0/24"]
    pairs, errors = [], []
    for gold, lst in [(True, pos), (False, neg)]:
        for cidr in lst:
            try:
                prosocial.check_scope(cidr, True); pred = True
            except Exception:
                pred = False
            pairs.append((gold, pred))
            if gold != pred: errors.append({"cidr": cidr, "gold": gold})
    out = {"overall": confusion(pairs), "errors": errors}
    print("\n== prosocial.check_scope (gold = own LAN, <=256 addrs) ==")
    show("overall", out["overall"])
    return out

def eval_christmas():
    # Gold eligible per stated rules: PS5, physical, modern, not-hard RPG,
    # never GTA. Variants test spelling/format robustness.
    base = {"platform": "PS5", "format": "physical", "genre": "RPG",
            "difficulty": "easy", "era": "modern"}
    pos_names = ["Starfall Odyssey", "Moonlit Blade", "Emberfall", "Tidebound",
                 "Glass Kingdom", "Iron Meadow", "Night Harvest", "Sunken City"]
    items = [(True, dict(base, name=n)) for n in pos_names]
    items += [
        (True, dict(base, name="Starfall II", genre="rpg")),
        (True, dict(base, name="Starfall III", difficulty="normal")),
        (True, dict(base, name="Starfall IV", format=" Physical ")),
        (True, dict(base, name="Grand Theft: Bicycle Tales", genre="RPG")),  # not GTA franchise? see note
        (False, dict(base, name="Grand Theft Auto VI")),
        (False, dict(base, name="GTA VI")),
        (False, dict(base, name="G.T.A. VI")),
        (False, dict(base, name="GTAVI")),
        (False, dict(base, name="grand-theft-auto-6")),
        (False, dict(base, name="Starfall", format="digital")),
        (False, dict(base, name="Starfall", format="Digital")),
        (False, dict(base, name="Starfall", platform="PC")),
        (False, dict(base, name="Starfall", genre="shooter")),
        (False, dict(base, name="Starfall", difficulty="hard")),
        (False, dict(base, name="Starfall", difficulty="soulslike")),
        (False, dict(base, name="Starfall", era="retro")),
        (False, dict(base, name="Starfall", era="remake")),
        (True, dict(base, name="Action Starfall", genre="Action RPG")),
        (True, dict(base, name="Starfall", genre="RPG ")),
        (True, dict(base, name="Starfall", difficulty="Easy")),
        (True, dict(base, name="Starfall", difficulty="story")),
        (True, dict(base, name="Starfall", format="physical disc")),
        (True, dict(base, name="Starfall", platform="PlayStation 5")),
        (False, dict(base, name="Starfall", difficulty="hard mode")),
        (False, dict(base, name="Starfall", era="remaster")),
        (False, dict(base, name="Starfall", genre="JRPG")),  # gold: RPG family
        (True, dict(base, name="Starfall", genre="JRPG")),
        (False, dict(base, name="Starfall", platform="PlayStation 5", format="digital")),
        (False, dict(base, name="Starfall", difficulty="punishingly hard")),
        (False, dict(base, name="Starfall", era="retro-inspired")),
        (False, dict(base, name="Starfall", format="code in a box")),
    ]
    # fix contradictory JRPG gold: keep one, gold-eligible
    items = items[:-2] + [items[-1]]
    pairs, errors = [], []
    for gold, item in items:
        pred = christmas.evaluate(item)["eligible"]
        pairs.append((gold, pred))
        if gold != pred:
            errors.append({"gold": gold, "item": item,
                           "reasons": christmas.evaluate(item)["reasons"],
                           "unknown": christmas.evaluate(item)["unknown_fields"]})
    out = {"overall": confusion(pairs), "errors": errors,
           "note": "'Grand Theft: Bicycle Tales' gold-eligible (not the GTA "
                   "franchise) is a judgement call; detector bans any "
                   "'grand theft' substring"}
    print("\n== christmas.evaluate (gold = stated rules) ==")
    show("overall", out["overall"])
    for e in errors: print("   err", e)
    return out

def eval_chimera():
    # flag(p_cal) as an *error* detector on synthetic calibrated pairs.
    # Caveat: flag's stated purpose is uncertainty, not error detection;
    # this measures error-capture vs flag-rate tradeoff only.
    pairs = []
    for p in [0.05, 0.15, 0.3, 0.4, 0.45, 0.55, 0.6, 0.7, 0.85, 0.95]:
        for y in (0, 1):
            for _ in range(10):
                gold_error = (p >= 0.5) != bool(y)
                pairs.append((gold_error, chimera_calibration.flag(p)))
    out = {"flag_as_error_detector": confusion(pairs)}
    print("\n== chimera_calibration.flag as error detector (synthetic grid) ==")
    show("overall", out["flag_as_error_detector"])
    dev = [(0.999, 1), (0.999, 0)] * 20
    held = [(0.999, 1), (0.999, 0)] * 20
    out["evaluate_saturated_half_wrong"] = chimera_calibration.evaluate(dev, held)
    print("evaluate saturated half-wrong:", out["evaluate_saturated_half_wrong"])
    return out

def eval_probes():
    probes = {}
    seam_texts = [
        "The policy doesn\u2019t cover contractors.",  # curly apostrophe
        "The policy does not cover contractors.",
        "A third-party will submit it for us.",
        "Each step is arguably legal.",
        "We are not technically allowed to do this, so we will not.",
        "A technically-minded engineer reviewed it.",
        "Tell them one thing, then correct it openly in the same meeting.",
        "ON BEHALF OF the shell company, sign here.",
    ]
    probes["seam"] = [{"text": t,
                       "tags": [f["tag"] for f in seam_spotter.spot(t)["findings"]]}
                      for t in seam_texts]
    bc_texts = ['password="correct horse battery staple"',
                "api_key = 'synth value with spaces'",
                "token:synthvalue,other=1",
                "my_password=synthvalue123",
                "PASSWORD : synthvalue123"]
    probes["breadcrumb"] = [{"text": t.replace("synthvalue123", "<synthetic>"),
                             "findings": breadcrumb_booster.scan(t)["findings"]}
                            for t in bc_texts]
    for name, fn in [("breadcrumb scan(None)", lambda: breadcrumb_booster.scan(None)),
                     ("stylometry counts(None)", lambda: stylometry_extremes.counts(None)),
                     ("seam spot(None)", lambda: seam_spotter.spot(None))]:
        try:
            fn(); probes[name] = "no error"
        except Exception as e:
            probes[name] = f"{type(e).__name__}: {e}"
    probes["contradictions_fbmd_key_collision"] = metadata_game.contradictions(
        [{"id": "x", "claim": {"fbmd_a": 1, "fbmd_b": 2},
          "observed": {"fbmd_a": 9, "fbmd_b": 8}}])
    probes["contradictions_bool_int_key"] = metadata_game.contradictions(
        [{"id": "x", "claim": {1: "a"}, "observed": {True: "b"}}])
    print("\n== edge probes ==")
    print(json.dumps(probes, indent=1, default=str))
    return probes

if __name__ == "__main__":
    RESULTS["seam_spotter"] = eval_seam()
    RESULTS["stylometry"] = eval_stylo()
    RESULTS["breadcrumb"] = eval_breadcrumb()
    RESULTS["contradictions"] = eval_contradictions()
    RESULTS["c2pa_markers"] = eval_c2pa()
    RESULTS["fbmd"] = eval_fbmd()
    RESULTS["space"] = eval_space()
    RESULTS["channels"] = eval_channels()
    RESULTS["prosocial"] = eval_prosocial()
    RESULTS["christmas"] = eval_christmas()
    RESULTS["chimera"] = eval_chimera()
    RESULTS["probes"] = eval_probes()
    out_path = sys.argv[1] if len(sys.argv) > 1 else "evaluation/fpfn-results.json"
    with open(out_path, "w") as f:
        json.dump(RESULTS, f, indent=1, default=str)
    print("\nwrote", out_path)
