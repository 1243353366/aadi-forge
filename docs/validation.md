# Validation (honest)

- Python 3.12.3: **52/52 unittest PASS** (2026-12-12 UNTESTED sweep), compileall clean,
  CLI demo smoke PASS (11 top-level sections).
- Go 1.23.4 (`go/canary`): **PASS** (2026-12-12) — gofmt clean after
  alignment fix, `go vet`, `go test`, `go test -race` all pass.
- Rust 1.100.1 (`rust/`): **PASS** (2026-12-12) — `cargo test` 2/2,
  `cargo fmt --check` clean after formatting fix, clippy -D warnings clean.
  Zero dependencies. FNV-1a there is
  explicitly non-cryptographic; Python uses SHA-256.
- Stella PNG: embed/extract round-trip verified, SHA-256 payload check,
  max channel delta 1. Resized 1536x2048 → 384x512 for repo size.
- Chimera calibration: concept on supplied pairs, small-n smoke, not
  validation; no parameter promotion without held-out replication.
- Seam spotter / stylometry / grievance sim: heuristics and synthetic
  models, unvalidated against human coding or real cases. Analogy ≠ evidence.
- Pixel cost: simulator accounting only; no request made, nobody charged.
- Christmas helper: supplied data only, prices may be stale, no purchase.
- UNTESTED sweep 2026-12-12 (`docs/untested-sweep-2026-12-12.md`):
  axe Chromium+Ladybird PASS forge pages (main landmark fixed),
  Stella screenshot exact-pixel LSB survives both engines, scaled/
  JPEG destroyed, heuristic FP/FN measured synthetic labelled.
  WAVE UNTESTED, deliberately not adopted (fail-loudly-or-boost rule, docs/scope-and-test-quality.md); Pa11y htmlcs optional manual gate scripts/pa11y-gate.sh.
