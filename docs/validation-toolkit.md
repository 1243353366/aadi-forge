# Validation toolkit: HTML/CSS, WAVE/axe, Python/Go line validation

Validation first, honest labels: PASS / FAIL / PARTIAL / **UNTESTED**
(unavailable validator is never a pass) / NOT APPLICABLE.

## HTML/CSS (metadata fragility game)

Checked 2026-12-12 on `examples/metadata-fragility-game.html`:
- PASS (local, stdlib): doctype, `lang="en"`, charset, viewport,
  title, single h1, table caption + `th scope="col"`, no script,
  no external references, no images (no alt-text surface),
  `html.parser` parses without error, CSS is one small style block
  (system font, line-height, table borders/padding, pre overflow).
- **WAVE: UNTESTED, deliberately not adopted** — API key + credits
  required (verified no-key request rejected). Per the redundancy
  rule in `docs/scope-and-test-quality.md` (fail loudly or boost,
  never fail silently), a network/key-gated API is not a pipeline
  dependency; manual WAVE-extension check remains an on-demand human
  sanity check. No borrowed/scraped keys.
- **Pa11y htmlcs: TESTED 2026-12-12** (0 errors, second engine;
  warnings/notices incl. contrast abstentions shown, no contrast
  corroboration); optional manual dev check `scripts/pa11y-gate.sh`
  (threshold 0, level error, warnings/notices included, 60s timeout,
  exit 1 errors / 2 npx missing / 3 tool failure, remote targets
  rejected because config passes --no-sandbox, no retries; npx
  download surface disclosed in script header).
- **axe: TESTED 2026-12-12** — axe-core 4.14.1 in Chromium 160 (pre-fix: best-practice landmark
  only, contrast PASS) and Ladybird 2026.50.1 post-`<main>`-fix
  (violations [], bounded /tmp installs, not repo deps). jsdom cannot clear contrast (incomplete). No WCAG
  conformance claim is made.
- Nu Html Checker / tidy / Stylelint: **UNTESTED** (unavailable).
- Contrast: browser-rendered axe PASS on forge pages 2026-12-12.

## SerenityOS / Ladybird browser research note

SerenityOS (Andreas Kling, 2018) built its own browser stack from
scratch: LibWeb (HTML/CSS/DOM/layout), LibJS, LibWasm. Ladybird spun
out as a cross-platform browser on those engines, later independent
of SerenityOS, using third-party plumbing (Skia, HarfBuzz, FFmpeg,
curl, OpenSSL) while the web platform itself is new code — not a
Chromium/Gecko/WebKit fork. Alpha reported November 2026 for macOS
Apple Silicon and Linux; project makes no security promises for the
alpha. Relevance here: a fourth independent engine is a useful
screenshot/rendering diversity target (different parser/layout/
compositing artifacts), but it is **not installed here — rendering
in Ladybird is TESTED 2026-12-12** (2026.50.1 alpha, axe identical
to Chromium, Stella exact-pixel LSB survives); SerenityOS itself
UNTESTED, and alpha security posture
means no sensitive browsing.
Sources: https://productwatch.io/stories/ladybird-enters-alpha-the-first-new-browser-engine-in-years-is-now-something-you-can-download
https://dishantsharma.dev/blog/ladybird-shipped-a-fourth-engine-and-it-kind-of-works-3aoe

## Python line validation (this repo)

- `python3 -m py_compile forge/*.py tests/*.py` — syntax, every line parsed.
- `python3 -m unittest discover -s tests` — behavior + regressions.
- `git diff --check` — whitespace/conflict markers.
- Independent adversarial review probing edge cases (separate agent,
  requirements + diff + tests, find defects not validate).
- Not used / UNTESTED here: ruff, mypy (near-vacuous without
  annotations), coverage, mutation testing, Hypothesis property
  fuzzing. Each would earn its supply-chain surface before adoption;
  stdlib-only runtime is the current supply-chain position.
- Line-level discipline: bounds before parse, redaction before
  report, shape-check before claim, unchecked containers named,
  verdict None, unavailable = UNTESTED.

## Go line validation

- Present in repo: `go/canary` (mutex, allowlist/cap) with tests.
- **PASS 2026-12-12, go1.23.4**: `gofmt -l .` clean (after alignment
  fix), `go vet ./...`, `go test ./...`, `go test -race ./...` pass.
- **Rust PASS 2026-12-12, rustc 1.100.1**: `cargo test` 2/2,
  `cargo fmt --check` clean (after formatting fix),
  `cargo clippy --all-targets -- -D warnings` clean.
