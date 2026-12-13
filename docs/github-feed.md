# GitHub feed + Chromium screenshot test

## Feed (2026-12-12)
Public GitHub API, unauthenticated, metadata only, private excluded.
`forge/github_feed.py` fetches owned repos (including forks) and starred
repos for `1243353366`, writes `data/github-snapshot.json`, builds
evidence graph `data/evidence-graph.json` (observed nodes, plausible
edges with competing explanations ordinary-first, verdict None).

Snapshot result: **47 owned public repos, 4 forks**
(gitleaks, openedgar, sugartrail, Zero-Breach-Toolkit), **1 starred**
(1243353366/orbital-fusion-console, also owned). Languages: Python 23,
none 8, TypeScript 6, HTML 4, JavaScript 3, PowerShell/Shell/Go 1 each.
Graph: 48 nodes, 48 edges. Unknown: motive, commit authorship, private
repos (excluded by design). Metadata presence is not a quality verdict.

Refresh: `python3 -c "from forge.github_feed import fetch_snapshot,build_graph; ..."`
(see module; paginated, hard cap 20 pages, public-only filter).

## Chromium screenshot Stella — TESTED 2026-12-12 (Playwright shell + Ladybird)
Aadi approved rendering/screenshotting `examples/stella-provenance.png`
in Chromium and committing detector results. Attempted headless
Bundled Chromium standalone headless refuses startup (WebGL domain
policy, reproduced). Playwright Chrome Headless Shell 160 and
Ladybird 2026.50.1 both rendered/screenshot successfully — see
`docs/untested-sweep-2026-12-12.md`. Cloning/building
chromium/chromium was not attempted (multi-GB, not needed).

Detector results that do exist:
- Original PNG: metadata instruction present, LSB self-loop verified.
- Exact-pixel re-encode (screenshot simulation): metadata stripped,
  LSB loop still verified.
- JPEG re-encode (prior test): LSB destroyed.
Real-browser verified: metadata stripped, LSB survives exact-pixel
1:1 in Chromium and Ladybird, destroyed by scaling/JPEG.
