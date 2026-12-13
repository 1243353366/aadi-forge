# UNTESTED sweep — 2026-12-12

Tested the previously UNTESTED surface. Synthetic labelled data only;
overall precision/recall below are artifacts of the stratum mix, not
field estimates. Stratum-conditional rates are the finding. One author
wrote data+labels, not blind to pattern lists; real calibration needs
independent labellers.

## Browser / accessibility

Tools (bounded, installed in /tmp, not repo dependencies):
axe-core 4.14.1, jsdom 31.2.0, playwright-core 1.66.0,
Chrome Headless Shell 160.0.8195.19, Ladybird 2026.50.1 alpha
(official .deb, sha256 verified, extracted to /tmp, offscreen Qt).

- **axe jsdom**: contrast/landmark/heading rules incomplete (no
  layout/paint) — jsdom cannot clear contrast. Forge pages:
  `region` best-practice only.
- **axe real Chromium**: forge game + opposite pages no WCAG
  violations; `landmark-one-main`/`region` best-practice — fixed by
  wrapping body content in `<main>` (generator updated to match).
  Contrast PASS on forge pages.
- **Ladybird TESTED**: rendered lab + both forge pages; axe inside
  Ladybird (WebDriver) identical results to Chromium on all 3 pages.
  Alpha caveats: CPU painting, fallback fonts, no security promise.
- **WAVE still UNTESTED**: API requires a registered key + credits;
  no-key request returns "API Key parameter not specified". Needs
  the repo owner to register; no key invented.

## Chromium / Ladybird screenshot — Stella detector

| Screenshot | Metadata | LSB | Self-loop |
|---|---|---|---|
| Chromium exact 384x512 DSF1 | stripped | survives | verified, pixel-identical |
| Chromium scaled / DSF2 | stripped | destroyed | no |
| Chromium JPEG q90 | — | destroyed (detector rejects non-PNG) | no |
| Ladybird exact | stripped | survives | verified, pixel-identical |
| Ladybird scaled | stripped | destroyed | no |

Prior exact-pixel simulation is now real-browser-verified in two
engines. Bundled Muse Chromium standalone headless remains blocked
by WebGL domain policy; Playwright shell used instead, not bypassed.

## Heuristic FP/FN (synthetic labelled)

- **seam_spotter** n=200: canonical recall 1.00, paraphrase recall
  0.00, hard-negative FPR 1.00, plain-negative FPR 0. Pure phrase
  matcher: detects surface form, not intent. Fixed: curly
  apostrophes, "does not/did not cover", "third-party will".
  Quoted/negated benign use still fires — plausible-at-most labelling
  is load-bearing.
- **stylometry counts** 48 texts: first P=.939 R=.738, third P=1.0
  R=.830, action verbs P=1.0 R=.227 (10-word past-tense list).
  Fixed: contractions/reflexives/possessives added, base verb forms
  added, counts(None) TypeError. Still list-matched only.
- **breadcrumb scan** n=100: P=.528 R=.560; alt-format recall .12,
  hard-negative FPR 1.00. Fixed: prefixed/suffixed keys
  (client_secret, AWS_SECRET_ACCESS_KEY), passwd/pwd/private_key,
  placeholder/env-ref/null values skipped.
- **metadata contradictions** n=100: P=.704 R=1.0, hard-neg FPR .84.
  Fixed: extra observed fields separated (`extra_observed`), 1 vs
  1.0 no longer a contradiction. Representational diffs (date/case/
  whitespace/order) still FP — no normalisation, by design labelled.
- **C2PA markers** n=40: P=.905 R=.950. Fixed: APP11 now requires
  `jumb` box (prefix-only FP removed).
- **FBMD detect** n=40: perfect on stated spec; anywhere-gold
  findings R=.714, findings-or-unchecked R=.964 (abstention channel).
- **space analyze** item n=100: P=.667 R=1.0; variant-present
  (case/plural/synonym) FPR 1.00 — exact-string presence only.
- **channel extraction** n=36: human/OCR P=.789 R=.833;
  metadata scraper P=1.0 R=.235; naive raw R=.794.
- **christmas** n=38: P=R=.737. Fixed: strip/casefold, Action RPG,
  physical disc, GTAVI, hard mode, remaster, non-PS5 platform.
- **prosocial scope** n=30: perfect. **chimera flag** as error
  detector near-chance (not its stated purpose).

Bottom line: phrase/lexicon detectors detect surface form, not
intent or presence. Structural detectors near-perfect on spec.

Reproducible: `evaluation/fpfn_eval.py` + `evaluation/fpfn-report.md` + `evaluation/fpfn-results.json` (rerun post-fix; numbers above are pre-fix measurement, fixes regression-tested separately).

## Pa11y htmlcs one-off (2026-12-12, second engine)

Pa11y 10.0.0, `--runner htmlcs --standard WCAG2AA`, installed in
`/tmp` only — **no permanent dependency added** (one-off second
opinion; axe in Chromium+Ladybird remains the receipt, WAVE still
UNTESTED/API-key, deliberately not chased).

- `examples/metadata-fragility-game.html`: **0 errors**, 1 warning,
  26 notices. Warning = 1.4.10 reflow on `<pre>`. Genuine fix:
  `white-space:pre-wrap;overflow-wrap:anywhere` in generator +
  example. htmlcs still warns on any `<pre>` (manual-check heuristic);
  the `<pre>` now wraps (verified 320px). Review also caught
  generator/example parity drift (`<main>` missing in generator)
  and table-driven page overflow at 320px — both fixed
  (generator regenerated example, table scroll container,
  parity test added).
- `examples/opposite-instructions.html`: **0 errors**, 1 warning
  (H42 heading heuristic on a bold label paragraph — not a heading,
  false positive), 24 notices (manual-check prompts).
- Notices are htmlcs "check that…" prompts, not failures.
