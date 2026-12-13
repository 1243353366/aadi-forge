# aadi-forge heuristic FP/FN — synthetic labelled evaluation

Script: `eval.py` (this directory). Raw numbers + all error examples:
`results.json`. Repo not edited (git status clean; existing suite 43/43
before evaluation). All data synthetic; no person verdicts anywhere.

## How to read these numbers (important)

Datasets are stratified into deliberately easy and deliberately hard
strata (canonical phrasing / paraphrase / hard negative / plain
negative). **Overall precision/recall is therefore an artifact of my
chosen stratum mix, not a field estimate.** The stratum-conditional
rates are the finding. Example sensitivity for seam_spotter, which
fires iff a listed phrase is present: precision in the wild equals
P(seam intent | phrase present) and recall equals P(canonical phrase |
seam intent) — if 10% of phrase-bearing texts express seam intent,
precision is 0.10; if 20% of seam-intent texts use a listed phrase,
recall is 0.20. Neither quantity is measured here; both need
representative labelled data.

Circularity limits: one author wrote detectors' test data and labels;
labels follow stipulated scenario intent/semantics, with detector
phrases deliberately present/absent per stratum (verified: no
paraphrase/plain item contains a detector phrase). Template
pseudo-replication exists (seam: 100 templates × 2 slot fillers;
relations: 8 templates × 5; space: suffix rotations), so Wilson CIs in
results.json understate uncertainty. Judgement-call golds are flagged
per section. Next step for real calibration: independent labellers and
paraphrases written without seeing the pattern lists.

## 1. seam_spotter.spot — n=200 (100 pos / 100 neg, 40 per tag)

Gold = stipulated speaker intent (seam exploitation vs benign).

| stratum | n | TP | FP | TN | FN | rate |
|---|---|---|---|---|---|---|
| canonical pos | 50 | 50 | – | – | 0 | recall 1.00 |
| paraphrase pos | 50 | 0 | – | – | 50 | recall 0.00 |
| hard neg (phrase, benign) | 50 | – | 50 | 0 | – | FPR 1.00 |
| plain neg | 50 | – | 0 | 50 | – | FPR 0.00 |
| overall (mix artifact) | 200 | 50 | 50 | 50 | 50 | P=R=FPR=FNR=0.50 |

Identical per tag (each 10/10/10/10) and for any-finding prediction
(no cross-tag firing in this set). The detector is an exact phrase
matcher: perfect on listed phrases, blind to paraphrase ("Split the
payment into pieces; judged one by one, none looks bad"), and fires on
every benign/quoted/negated use ("never argue 'technically allowed'…",
"a tomato is, strictly speaking, a fruit"). Edge probes: curly
apostrophe "doesn't cover" missed; "does not cover" missed;
"third-party will" (hyphen) missed; "each step is arguably legal"
missed; "technically-minded engineer" fires; "We are not technically
allowed…, so we will not" fires. Mitigation already in module:
findings labelled `plausible_explanation_at_most`, verdict None — the
risk is only if a consumer thresholds finding counts.

Suggested fixes (not applied): normalise curly apostrophes/hyphens;
add `does not`/`do not` variants; suppress or down-weight quoted/
negated/training contexts; document in README that recall on
paraphrase is ~0 by design and precision = base rate of intent among
phrase users.

## 2. stylometry_extremes.counts — 48 texts, count accuracy

Not a classifier; FP/FN measured as count-instance matching vs
linguistic gold (all personal pronouns of that person incl.
contractions; all lexical action verbs, any inflection). FPR is
undefined in this framing (no true-negative instances); precision/
recall/exact-match reported.

| category | TP | FP | FN | precision | recall | exact texts | MAE |
|---|---|---|---|---|---|---|---|
| first_person | 31 | 2 | 11 | 0.939 | 0.738 | 36/48 | 0.271 |
| third_person | 39 | 0 | 8 | 1.000 | 0.830 | 41/48 | 0.167 |
| action_verbs | 17 | 0 | 58 | 1.000 | 0.227 | 12/48 | 1.208 |

Misses are systematic lexicon gaps: us/mine/ours/myself/ourselves,
hers/theirs/herself/themselves, contractions (I'm, we've, she's,
they've — tokeniser keeps "i'm" as one token, matching nothing), and
action verbs outside the 10-word past-tense list (runs, taking,
grabbed, sprinted, thanked…). FPs: roman numeral "Section I",
"me-time workshop". Count-matching also hides instance swaps
("A watched pot never boils": gold action=boils, pred=watched, count
agrees). third_share_of_pronouns: mean signed bias +0.028, mean |bias|
0.028, max |bias| 0.50 ("It's mine, he said": gold 0.50, pred 1.00);
undefined (None) on 5/41 texts that do contain gold pronouns.
extremes(): 1 distinct share across 4 stipulated causes — by design;
cause classification FP/FN not meaningful, and any threshold on share
would flag all four or none. counts(None) raises AttributeError
(seam_spotter raises a clean TypeError).

Suggested fixes: expand pronoun sets (us/mine/ours/reflexives/hers/
theirs), split contractions, rename action_verbs to reflect the
10-verb lexicon or lemmatise; report share with denominator.

## 3. breadcrumb_booster.scan — n=100 (50/50)

Gold = real-looking credential value present (synthetic values).
Placeholders/env-refs/redacted/dummies gold-negative (judgement call:
flagging them is FP for "dangerous presence", though harmless).

| stratum | n | TP | FP | TN | FN | rate |
|---|---|---|---|---|---|---|
| canonical `key=value` | 25 | 25 | – | – | 0 | recall 1.00 |
| alt format | 25 | 3 | – | – | 22 | recall 0.12 |
| hard neg (placeholder etc.) | 25 | – | 25 | 0 | – | FPR 1.00 |
| plain neg | 25 | – | 0 | 25 | – | FPR 0.00 |
| overall (mix artifact) | 100 | 28 | 25 | 25 | 22 | P=0.528 R=0.560 FPR=0.500 FNR=0.440 |

Alt-format misses: client_secret, AWS_SECRET_ACCESS_KEY, auth_token,
db_password, MY_TOKEN, GITHUB_TOKEN (the `\b` before the key fails
after `_`, so any prefixed key is invisible), passwd/pwd/private_key/
signing_key/credentials, Authorization: Bearer, JSON "apiKey",
access_token in URL, PEM block, "the password is …". Detected alt:
x-api-key, bare token=, and one more canonical-shaped. Hard-neg FPs
include api_key=${API_KEY}, api_key=<redacted>, password: ********,
token: null, password="" — i.e. exactly the safe patterns a provenance
scan should bless. Probes: value_length truncates at spaces
(password="correct horse…" → 8) and overruns commas
(token:synth,other=1 → 18); my_password= missed; scan(None) TypeError
with unhelpful message.

Suggested fixes: allow `[_-]`-prefixed key names (drop `\b` or use
`(?<![A-Za-z])`), add passwd/pwd/private_key/Bearer/PEM/camelCase
JSON, allowlist placeholder values (${…}, <redacted>, changeme,
YOUR_…, ****, null/none/true), quote-aware value capture.

## 4. metadata_game.contradictions — n=100 records (50/50)

Gold = semantic contradiction; extra/missing observed fields are not
contradictions (missing = unknown); representational differences
(1 vs 1.0, True vs 1, "2026" vs 2026, date format, name case/
whitespace, unicode normalisation, tag order, float repr) gold-neg.

| rule | TP | FP | TN | FN | P | R | FPR | FNR |
|---|---|---|---|---|---|---|---|---|
| P1 contradictions non-empty | 50 | 21 | 29 | 0 | 0.704 | 1.000 | 0.420 | 0.000 |
| P2 not happy_path | 50 | 25 | 25 | 0 | 0.667 | 1.000 | 0.500 | 0.000 |
| field-level (P1) | 51 | 23 | 36 | 0 | 0.689 | 1.000 | 0.390 | 0.000 |

Perfect recall, poor precision on representational noise: hard-neg
FPR 21/25 (P1). Defects: extra observed fields counted as
contradictions (diffs = diffs + extra); type-strict equality
(1≠1.0, True≠1 — deliberate in code, but semantically FP here);
no normalisation of any kind; missing-only and empty-claim records
are not happy_path (P2 FP), conflating unknown with contradiction;
keys containing "fbmd" all collapse to duplicate "redacted" entries
(two distinct contradictory fields → ["redacted","redacted"]);
non-string keys silently redacted (claim {1:"a"} vs {True:"b"} →
["redacted"], and 1==True key collision hides the field name).

Suggested fixes: separate extra_fields from contradictions; optional
normalisation layer (numeric equality, date parsing, case/space/
unicode folding) labelled as such; happy_path tri-state
(consistent / contradictory / insufficient); numbered redaction
(redacted_1, redacted_2).

## 5. metadata_game.detect_c2pa_markers — n=40 (20/20)

Gold = valid container marker (PNG caBX+CRC before IEND; JPEG APP11
JP + 'jumb' box). TP19 FP2 TN18 FN1, P=0.905 R=0.950 FPR=0.100
FNR=0.050. FPs: APP11 "JP…free" and bare "JP" (detector checks JP
prefix only, not jumb box type). FN: caBX after a CRC-corrupt
ancillary chunk (parser breaks at first bad CRC). Correctly ignores
caBX in text data, after IEND, lowercase types, scan-data bytes.

Suggested fix: require jumb box type after JP; continue past corrupt
ancillary PNG chunks with an "unchecked" note instead of breaking.

## 6. image_metadata.detect_fbmd — n=40 (20 checked-pos / 20 checked-neg)

| gold | prediction | TP | FP | TN | FN | P | R | FPR | FNR |
|---|---|---|---|---|---|---|---|---|---|
| checked container | findings | 20 | 0 | 20 | 0 | 1.000 | 1.000 | 0.000 | 0.000 |
| checked container | findings∨unchecked | 20 | 7 | 13 | 0 | 0.741 | 1.000 | 0.350 | 0.000 |
| anywhere in file | findings | 20 | 0 | 12 | 8 | 1.000 | 0.714 | 0.000 | 0.286 |
| anywhere in file | findings∨unchecked | 27 | 0 | 12 | 1 | 1.000 | 0.964 | 0.000 | 0.036 |

Best-engineered detector in the repo: perfect on its stated spec, and
the unchecked_containers abstention channel rescues 7/8 out-of-spec
placements (headline dataset, JPEG comment/EXIF, PNG IDAT/private
chunk, non-Photoshop APP13, malformed IPTC tail). One silent miss:
FBMD-shaped value embedded in IPTC 2:40 text ("note FBMD… note") —
whole-value match fails and no unchecked note is emitted, because
unchecked checks cover non-Instructions datasets and non-APP13
segments but not embedded-in-Instructions. Suggested fix: emit
unchecked note when 2:40 contains an FBMD-shaped substring.

## 7. space_experiment.analyze_space — item-level n=100

Gold missing = semantically absent (case/whitespace/plural/synonym/
abbreviation/hyphen variants of present items are gold-present).

TP50 FP25 TN25 FN0, P=0.667 R=1.000 FPR=0.500. Exact-present FPR
0/25; variant-present FPR 25/25 (exact string identity; case
sensitivity is documented in tests). Relations responsibility_gap
(n=40, 8 templates×5): TP10 FP5 TN15 FN10, P=0.667 R=0.500
FPR=0.250 FNR=0.500 — vacuous assumptions ("someone checked", "TBD")
count as covered (FN); case-variant party name ("Frontend" present,
relation says "frontend") counts as gap (FP).
Suggested fixes: optional normalisation (case/space/hyphen/plural)
with the raw lists preserved; vacuous-assumption denylist or minimum
specificity check.

## 8. space_experiment channel extraction (private helpers) — n=36 pages

Gold = instruction (either polarity) actually in that channel.
Quoted-discussion visible text gold-human-positive (labelling choice).

| channel | TP | FP | TN | FN | P | R | FPR | FNR |
|---|---|---|---|---|---|---|---|---|
| human_ocr | 15 | 4 | 14 | 3 | 0.789 | 0.833 | 0.222 | 0.167 |
| metadata_scraper | 4 | 0 | 19 | 13 | 1.000 | 0.235 | 0.000 | 0.765 |
| dom_text_content (any-channel gold) | 22 | 0 | 2 | 12 | 1.000 | 0.647 | 0.000 | 0.353 |
| naive_raw (any-channel gold) | 27 | 0 | 2 | 7 | 1.000 | 0.794 | 0.000 | 0.206 |

Human FPs: display:none, visibility:hidden, template, noscript text
read as visible. Metadata FNs: single-quoted meta, alt, aria-label,
title attr, script string, style, head title, display-none/template/
noscript (not in meta/comment/data-attr channels), paraphrased
instructions. All paraphrases missed by every channel (exact-phrase
_which). Several blind spots are already documented in the code
comment (display:none/template/noscript/single-quote/alt) — this
quantifies them; aria/title/script/style/head-title/paraphrase are
additional. Scope note: helpers are private and documented as scoped
to render_html() shapes, so this measures generalisation beyond spec,
not spec compliance (simulate() on own pages is exact by construction).

## 9. Extras

- prosocial.check_scope n=30 (15/15): TP15 FP0 TN15 FN0. Perfect on
  private/loopback/link-local/ULA vs public/CGNAT/multicast/>256-addr/
  host-bits/zone-id. (CGNAT gold-reject is a judgement call.)
- christmas.evaluate n=38 (19/19): TP14 FP5 TN14 FN5, P=R=0.737,
  FPR=FNR=0.263. Exact-string field matching: "Action RPG", "JRPG",
  "RPG " (trailing space), "physical disc" rejected (FN);
  "GTAVI", "hard mode", "punishingly hard", "remaster", PC platform
  eligible (FP). "Grand Theft: Bicycle Tales" banned by substring
  (judgement-call gold). "PlayStation 5"+digital correctly rejected
  via format rule, but platform itself never required to be PS5.
- chimera_calibration.flag as error detector, synthetic grid n=200:
  TP60 FP60 TN40 FN40, P=0.500 R=0.600 — near-chance, but error
  detection is not flag's stated purpose (uncertainty); on saturated
  half-wrong pairs evaluate() gives flag_rate 1.0, error_capture 1.0,
  Brier 0.499→0.291. No defect claimed.
- Not measured (no detection/classification to score): canary_sensor
  (allowlist counter), emotion_naming, grievance_sim, pixel_cost,
  evidence_graph, github_feed, stella_pixel (codec round-trip, already
  regression-tested), metadata_game.verify_claim (deterministic
  truth table, tested), simulate() functions (exact by construction).

## Bottom line for the scope doc

FP/FN now measured on synthetic labelled data for seam, stylometry,
breadcrumb, contradictions, C2PA markers, FBMD, space analysis +
channels, prosocial, christmas, chimera flag. Headline: phrase/lexicon
detectors (seam, breadcrumb, stylometry action verbs) have
stratum-conditional recall 1.00 canonical / 0.00–0.12 paraphrase-or-
alt-format and FPR 1.00 on hard negatives — they detect surface form,
not intent/presence, and their guardrail labelling (verdict None,
alternatives listed) is load-bearing. Structural detectors (FBMD,
C2PA markers, prosocial) are near-perfect on spec; contradictions and
analyze_space trade perfect recall for representational FPs. None of
these numbers estimates field performance without representative
labelled data and independent labellers.
