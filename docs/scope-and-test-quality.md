# Scope discipline and test quality

The framework sections below are a shared template used across the author's
repositories, deliberately identical so the rule does not drift; the bucket
table and current-state assessment at the end are specific to this repository.

> **Discover broadly. Implement narrowly. Verify completely.**

Scope creep is not curiosity. The failure pattern is: identify a problem,
find an interesting mechanism, discover that mechanism connects to another
problem, expand the architecture to account for the connection, and let the
original project become substantially larger. The correction is to separate
discovery from implementation. A useful discovery is not automatically a new
requirement, and expansive thinking does not require every thought to become
an architectural commitment.

## Four buckets, decided explicitly

Every idea, mechanism, component, and connection belongs in exactly one
bucket for the current version. Moving an item between buckets is a decision,
recorded as such — not something that happens because code was easy to add.
Verification owed on core scope is part of core scope, not research backlog:
parking it there would let core claim completeness it has not earned.

| Bucket | Question it answers |
|---|---|
| **Core scope** | What must work — and be verified — for this version to be complete? |
| **Research backlog** | What interesting things have been discovered but not yet earned implementation? |
| **Future scope** | What named items genuinely belong in the next version, after core is verified? |
| **Out of scope** | What is deliberately not being built, even if possible or interesting? |

1. A discovery enters the research backlog by default. Promotion needs a
   stated reason tied to the project's purpose, not mere adjacency.
2. Core scope is frozen while it is being verified. New connections found
   during verification go to the backlog; they do not reopen core.
3. Out of scope is a positive decision, named so it is not re-litigated or
   quietly re-added. A deferred governance decision is future scope, not out.
4. If everything is core, nothing is. A core that cannot be listed on one
   screen is not yet scoped. Future scope must name items, not tautologies.

## Test-suite quality: count is not coverage

A large test suite is useful, but — hypothetical example — 400 tests do not
necessarily mean 400 independent behaviors have been validated. Count
measures how many checks exist, not how many distinct behaviors, failure
modes, or error directions they can catch. The criteria below are normative
(must/should), not a description of this repository's current suite; the
current-state assessment after the bucket table says where this repo stands.

| Quality | Criterion |
|---|---|
| **Failure-mode coverage** | Tests must target important failure modes — malformed input, missing dependencies, unavailable services, interruption, concurrency, boundaries — not only the happy path. |
| **Regression detection** | Tests must be able to fail when correct behavior breaks; golden baselines/pinned outputs should exist where drift matters, and each fixed defect should gain a regression test. |
| **Independent expected results** | Expected values must come from a source independent of the implementation — hand-computed cases, a second implementation, published data, held-out sets — never the code's own output copied back. A classifier must not validate itself with its own predictions. |
| **Negative tests** | Inputs that must be rejected, refused, or labelled insufficient must be tested as explicitly as inputs that must succeed. |
| **Integration tests** | Components must be tested across real boundaries, not only in isolation; relational failures live between components. |
| **False positives and false negatives** | Where the system detects or classifies, both error directions must be measured and reported separately; neither alone is the quality claim. Where it does not classify, the equivalent both-directions check (e.g. friction applied vs withheld, refusal vs compliance) must be named instead. |

Mutation testing, property tests, and independent adversarial review are
adopted only where they earn their surface. An unavailable validator is
UNTESTED, not passed.

## Redundancy: fail loudly or boost, never fail silently

A redundant check earns its place only if it does one of two things:

1. **Fails loudly.** It runs, returns a clear pass/fail signal (exit
   code), and stops the pipeline on failure so a human can fix it or
   bypass it manually. Missing tool, missing network, timeout, or
   crash is a loud failure with a named cause — never a silent pass,
   never reported as green, never retried-and-hidden. No
   wait-and-retry logic around validators: retrying a failed check
   until it passes is hiding a silent failure. If it fails, it fails.
2. **Boosts the system.** It adds genuinely independent coverage — a
   different engine, rule set, or artifact space — not a second
   wrapper around the same engine producing duplicate confirmation.

Redundancy that does neither is a dependency that can fail silently
and break everything else. It is not adopted, however nice it sounds.

Applied to accessibility validation here:

| Layer | Role | Failure behavior |
|---|---|---|
| axe-core (Chromium + Ladybird) | Primary receipt (dated one-off runs 2026-12-12, not wired into CI/pre-commit; no axe script in repo) | Violations found were fixed and re-verified; incomplete (e.g. gradient contrast, 230 nodes lab) is reported as incomplete, never as pass. Calling it a gate would overclaim automation that does not exist |
| Pa11y `--runner htmlcs --threshold 0 --level error` | Secondary manual check, different engine (HTML CodeSniffer, not axe; Pa11y is a multi-runner wrapper, pinned to the single htmlcs runner so attribution stays with one engine) | Optional dev script `scripts/pa11y-gate.sh`, not wired into CI/pre-commit; stops at first failing target; warnings/notices included in output so contrast abstentions (231 lab) are visible, only errors fail; exit 1 = errors, 2 = npx missing, 3 = tool failure/remote target rejected; 60s timeout; no retries. npx downloads pa11y@10.0.0 (transitive deps unpinned, caches in ~/.npm and ~/.cache/puppeteer) — that surface is why it stays optional. Its config passes `--no-sandbox` unconditionally, so the script rejects remote URLs: local/trusted files only |
| Manual browser-extension check (e.g. WAVE extension) | Human sanity check, on demand | Manual by design; not automated, not a pipeline dependency, and provides zero current coverage until a human actually runs it and records the result — it is a fallback, not a layer with a receipt |
| WAVE API | **Not adopted** | Requires registered key + credits and a network call; an API outage or rate limit could fail silently behind a green pipeline. WAVE remains UNTESTED, deliberately not chased; no borrowed or scraped keys, ever |
| Ensemble wrappers (many engines behind one tool) | **Not adopted** | One broken dependency can be swallowed by the wrapper; failure attribution disappears |
| "oxaria" (claimed Rust/litehtml contrast binary) | **Unverified claim, not adopted** | Claim supplied in conversation 2026-12-12 (no source given); searched that day (web, crates.io, GitHub): no Rust accessibility tool by that name found. Rust bindings for litehtml do exist (`litehtml`/`litehtml-sys` crates), but litehtml itself is a C++ HTML/CSS layout engine that does not draw and is not fully standards-compatible, so "calculates CSS contrast perfectly" is unsupported. A tool that cannot be verified to exist cannot fail loudly or boost anything; it stays in the research backlog until a real artifact, source, and license are produced |

This section and `scripts/pa11y-gate.sh` are duplicated in the
sibling repository (aadi-forge / cognitive-stylometry-lab) with only
default targets differing; keep copies in sync or record divergence —
duplicated redundancy that drifts silently is the failure mode above.

The rule generalizes beyond accessibility: any validator, checker, or
redundant layer added to these repositories must name, before
adoption, (a) what independent coverage it adds, and (b) exactly how
it fails — loudly, with what signal, and what a human does next.
Unavailable validator = UNTESTED, not passed (above) is the same
philosophy at the reporting layer.

## This repository's buckets

| Bucket | Contents |
|---|---|
| Core scope | The existing lab as built: 10 numbered modules plus the 5 "+" rows in README (pixel cost simulator, Stella pixel provenance, Meta metadata, GitHub feed, space experiment); OCR/VLM denial-of-wallet is a research doc, not a module — the sprawl already exists and is named, not denied. Core is complete when what exists is verified per module, not when another module is added. axe/Ladybird/Chromium screenshot, Pa11y htmlcs second engine, and heuristic FP/FN done 2026-12-12 (docs/untested-sweep-2026-12-12.md); WAVE deliberately not adopted (see redundancy section), so it is not verification owed. Test count 52/52. |
| Research backlog | Verifying whether any real "oxaria"-like Rust contrast tool exists (claim unverified 2026-12-12; no adoption without artifact/source/license); deep validation of one module at a time (seam spotter, metadata game in a real browser); Go/Rust parity beyond smoke depth. |
| Future scope | Promoting one validated module into its own focused repository, if evidence earns it. |
| Out of scope | Adversarial compute-burn / denial-of-wallet payloads, causing charges to others, external callbacks, tracking other people, adding any new module before the existing fifteen are verified, WAVE API or any borrowed/scraped API key, silent-retry validator logic, ensemble accessibility wrappers, and unverified tools (e.g. "oxaria") as dependencies. |

Current state vs criteria: Python/Go/Rust smoke+regression pass; failure-mode and negative tests exist for several modules; independent expected results are partial (synthetic fixtures, some hand-computed); integration is demo-level; FP/FN measured synthetic labelled (surface-form detectors, paraphrase recall ~0); mutation/coverage UNTESTED.
