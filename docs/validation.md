# Validation (honest)

- Python: unittest suite in `tests/` — run before commit, results in commit report.
- Go (`go/canary`): **UNTESTED** — no Go toolchain in this environment
  (`go: command not found`). Code is stdlib-only with tests included;
  unavailable validator ≠ passed.
- Rust (`rust/`): **UNTESTED** — no cargo/rustc in this environment.
  Zero dependencies, tests included in `lib.rs`. FNV-1a there is
  explicitly non-cryptographic; Python uses SHA-256.
- Stella PNG: embed/extract round-trip verified, SHA-256 payload check,
  max channel delta 1. Resized 1536x2048 → 384x512 for repo size.
- Chimera calibration: concept on supplied pairs, small-n smoke, not
  validation; no parameter promotion without held-out replication.
- Seam spotter / stylometry / grievance sim: heuristics and synthetic
  models, unvalidated against human coding or real cases. Analogy ≠ evidence.
- Pixel cost: simulator accounting only; no request made, nobody charged.
- Christmas helper: supplied data only, prices may be stale, no purchase.
