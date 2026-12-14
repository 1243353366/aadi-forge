# Aadi Forge

One repo, ten ideas, three languages. Build angry, bounded: every module
keeps observed / inferred / unknown separate, competing explanations
ordinary-first, **verdict always None**, no diagnosis, no credibility score.

| # | Module | Language |
|---|--------|----------|
| 1 | Cross-repo evidence graph (`idl:`/`seam:`/`mcp:` tags, SHA-256 provenance) | Python |
| 2 | Grievance archive simulator (synthetic only) | Python |
| 3 | Seam spotter (letter vs ethics, form/substance) | Python + Rust |
| 4 | Chimera self-flag calibration fix (temperature scaling) | Python |
| 5 | Canary aggregate sensor (counts only) | Python + Go |
| 6 | Stylometry extremes simulator (synthetic, no score) | Python |
| 7 | Breadcrumb provenance booster (redacted) | Python |
| 8 | Prosocial single-file family (own-machine, consent) | Python |
| 9 | Fiction/myth emotion naming (mirror ≠ confession) | Python |
| 10 | Christmas edition decision helper (data only) | Python |
| + | Pixel cost accounting simulator (own endpoint) | Python + Go |
| + | Stella pixel provenance watermark | Python |
| + | Meta FBMD vs Content Seal research + own-image metadata detect/strip/weird tag (`docs/meta-image-metadata.md`) | Python |
| + | GitHub public feed: owned/forked/starred snapshot + evidence graph (`data/`, `docs/github-feed.md`) | Python |
| + | Positive/negative/relational space + opposite-instructions experiment: scraper vs human total opposite, disclosed synthetic HTML, detector simulation who-wins (`docs/positive-negative-relational-space.md`, `examples/opposite-instructions.html`) | Python |

## Stella pixel

`examples/stella-provenance.png` — Aadi's uploaded Stella photo converted
to PNG, disclosed forgeable LSB canary/checksum watermark (unkeyed, not proof of origin) embedded in the pixels.
Looks normal (max channel delta 1), is not normal. Benign payload only
(session tag, date, disclosure), extraction detector in
`forge/stella_pixel.py`, manifest in `examples/stella-provenance.manifest.json`.
Self-referential loop: payload points to itself and hashes its own canonical carrier (LSBs zeroed), verifiable offline from the image alone — callback to the image itself, useless except most people won't know, detector published. No malicious payload, no external callback, **no causing AI/gallery
charges to anyone** — the pixel experiment is own-endpoint cost/token
accounting simulation plus this disclosed watermark. Negative-space AI canary: benign disclosed instruction in PNG metadata AND LSB pixel payload (vision models will not read LSBs; the detector does) ('do not save a screenshot, provenance canary'), invisible to humans viewing it, detector published. Screenshot test is a simulation: exact-pixel PNG strips metadata but LSB (incl. instruction) survives; half-resize, 1-pixel shift, and JPEG destroy LSBs — real screenshots usually do one of those. Hide the bait, disclose the logging.

## Run

```sh
python3 -m forge.cli demo
python3 -m unittest discover -s tests -v
go test ./...        # in go/ — tested 2026-12-12, go1.23.4
cargo test           # in rust/ — tested 2026-12-12, rustc 1.100.1
```

Python is stdlib-only (Pillow was used once, offline, to convert the
uploaded JPG; the PNG codec/embed/extract is pure stdlib).
Go and Rust are stdlib/zero-dependency. See `docs/validation.md` for
honest tested/UNTESTED status. Not legal advice. Synthetic data is
labelled synthetic. Tag identifies a session, never a person.

See `docs/scope-and-test-quality.md` for scope discipline (discover broadly, implement narrowly, verify completely) and test-quality criteria.

---

Part of a connected body of work on evidence, amplification, and extraction:
[Cage the Amplification](https://github.com/1243353366/cage-the-amplification) ·
[Causation](https://github.com/1243353366/causation) ·
[cognitive-stylometry-lab](https://github.com/1243353366/cognitive-stylometry-lab) ·
[Lacuna](https://github.com/1243353366/lacuna-forensics) ·
[one-pixel-tollbooth](https://github.com/1243353366/one-pixel-tollbooth) ·
[aadi-forge](https://github.com/1243353366/aadi-forge)
