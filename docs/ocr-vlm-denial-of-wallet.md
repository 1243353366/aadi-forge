# OCR, VLM verbose induction, and denial of wallet

Research note, defensive only. No attack optimization, no perturbation
recipe, and no adversarial perturbation is embedded in the Stella image.
The Stella PNG carries a disclosed benign provenance canary plus a disclosed benign AI-directed canary instruction in metadata and LSB payload; no adversarial perturbation.
Verdict: None. Observed / inferred / unknown stay separate.

## Short answer

[inference] Making standalone OCR itself burn much compute is likely poor ROI; modern OCR may itself be autoregressive VLM decoding, and image-token/resolution costs can dominate short outputs. Published research shows crafted
inputs can induce pathological verbosity or repetitive loops in some
models, increasing tokens, latency, energy, and pay-per-use cost.
That is a denial-of-wallet / unbounded-consumption risk for the
operator of the pipeline, not a reliable "screenshot tax": it only
matters if the other party feeds the image to a vulnerable model,
and the perturbation survives preprocessing. Caps bound loss but do not break the chain; even capped outputs at volume cost. Who pays depends on operator/key-holder/pricing model. VTIA is gray-box and LingoLoop primarily white-box in cited settings, so transfer to a stranger's closed pipeline is uncertain.

## Verified research

### OCR / ViT text attacks

Boucher et al., "When Vision Fails: Text Attacks Against ViT and OCR"
(arXiv:2306.07033) report Unicode combining diacritical marks can
create small rendered perturbations that substantially reduce OCR/ViT
accuracy, with performance drops around 60% to 92.6% in their setups,
while their user study found human comprehension largely unaffected for tested examples. This requires a text-encoding/rendering path, not pixels in a dog PNG, and is an accuracy result, not evidence OCR compute explodes. Source: https://arxiv.org/pdf/2306.07033

### VTIA

"An Image Is Worth Ten Thousand Words: Verbose-Text Induction Attacks
on VLMs" (arXiv:2511.16163) proposes VTIA and reports output-length
multipliers in its experiments including BLIP-2 121.90x,
InstructBLIP 87.19x, LLaVA 9.44x, and Qwen2-VL 6.48x. A supplied
claim of Gemma-3 2.33x was not verified from the sources checked
here, so it is excluded as unverified. Multipliers are model,
prompt, decoding-limit, and baseline dependent; a ratio against a
very short clean caption is not a universal cost multiplier.
Source: https://arxiv.org/html/2511.16163v1/

### LingoLoop

Fu et al., "LingoLoop Attack: Trapping MLLMs via Linguistic Context
and State Entrapment into Endless Loops" (ICLR 2026;
arXiv:2506.14493) report driving models to generation limits and,
when limits are relaxed, up to 367x more tokens than clean inputs on
Qwen2.5-VL-3B, with commensurate energy increase. The relaxed-limit
condition matters: production caps bound the loss.
Source for 367x: https://mlanthology.org/iclr/2026/fu2026iclr-lingoloop/ (ICLR version; arXiv v1 reported a lower figure).

### Inflate3D

Sun et al., "Infinite Babble: Inflating 3D Vision-Language Model
Inference Overhead via Adversarial Geometric Perturbation"
(Findings of ACL 2026, 2026.findings-acl.259) report Inflate3D
amplifies 3D-VLM output length and energy consumption by up to
6.45x on standard benchmarks. This is 3D assets, not a dog PNG;
the shared pattern is EOS suppression / pathological verbosity.
Source: https://aclanthology.org/2026.findings-acl.259/

### OWASP framing

OWASP LLM10:2025 Unbounded Consumption covers excessive uncontrolled
inference leading to denial of service, economic loss / denial of
wallet, model theft, and degradation. OWASP supports rate limits, input validation, and monitoring; token budgets/hard caps/circuit breakers/cost attribution below are [inference] synthesis.
Source: https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/

### Perturbations are detectable/removable

Foerster et al., "LightShed: Defeating Perturbation-based Image
Copyright Protections" (USENIX Security 2025) identify and remove
perturbations from Glaze/Nightshade-style protections, reporting
99.98% true-positive and 100% true-negative detection for
Nightshade in their setting. That is training-poisoning protection removal, not evidence inference-time verbose perturbations are removable; permanence is [unknown], not assumed.
Source: https://www.usenix.org/conference/usenixsecurity25/presentation/foerster

## Weird forensics / artifact-leak patterns

Patterns across VTIA, LingoLoop, Inflate3D, OCR attacks, Glaze/
Nightshade/LightShed, and this repo's Stella canary:

1. **Human/model perception gap.** Looks normal to humans, not normal
   to a model or detector. Negative space is a channel.
2. **EOS is the seam.** Verbose attacks converge on delaying or
   suppressing end-of-sequence, or trapping generation in loops.
   Law-seam analogue: follow decoding rules to the letter, still
   exhaust the wallet.
3. **Cost asymmetry is the artifact.** The leak is not only data;
   it is tokens, latency, energy, and bill. Forensics should log
   output length, repetition rate, EOS position, cost per request,
   and input hash, not only content.
4. **Baseline ratios mislead.** 367x against a short clean output
   with relaxed caps differs from 367x production cost. Record
   absolute tokens, caps, model, prompt, and preprocessing.
5. **Preprocessing is a competing explanation.** Resize, JPEG,
   screenshot compositing, denoising, or OCR normalization may
   destroy a perturbation or an LSB canary. Absence after transform
   is not proof of absence before.
6. **Detector asymmetry.** A published detector makes a canary inspectable, not proof of provenance; disclosure does not by itself settle ethics of AI-directed instructions.
7. **Self-reference is weak evidence.** A payload pointing to itself
   proves internal consistency, not origin. Unkeyed checksums are
   forgeable. Presence is directly present; meaning is at most
   plausible; verdict None.
8. **Pipeline dependence.** No VLM, no verbose induction. A saved image or human viewer breaks the chain; a capped API bounds loss.
   Attribution of cost to an image requires pipeline logs.

## Artifact layers

Labels: **[verified]** = reported in cited source; **[inference]** =
analogy or synthesis by this repo, not a source claim; **[unknown]**
= not established.

| Layer | Artifact | Human sees | AI/OCR sees | Leak / forensic value |
|---|---|---|---|---|
| Visible content | Dog, text, scene | Meaning, context **[inference]** | Pixels/tokens **[verified: models process rendered input, Boucher et al.]** | Baseline; ordinary explanation first |
| Encoding | Unicode combining marks | Largely readable **[verified: user study]** | OCR/ViT accuracy drops 60-92.6% in setups **[verified]** | Encoding/rendering gap |
| Pixel LSB | Stella provenance canary | Normal photo **[inference from delta-1 design]** | Vision model likely ignores LSB; detector reads it **[inference]** | Provenance if disclosed; forgeable |
| Metadata | PNG text chunks | Invisible in normal viewing **[inference]** | Pipeline may strip or ingest **[unknown per pipeline]** | Chain-of-custody clue, easily stripped |
| Embedding | Visual tokens aligned to prompt-like state | Nothing | Verbose generation in VTIA setups **[verified]** | Behavior reveals layer humans cannot inspect |
| Decoding | EOS delay, loops, repetition | Long/repetitive output | Token/cost explosion **[verified LingoLoop/Inflate3D]** | Cost artifact; log absolute tokens |
| Economic | Bill, latency, queue delay | Slow/expensive service | Pay-per-use meter **[verified OWASP framing]** | Denial-of-wallet evidence needs logs |
| Transform history | Screenshot, resize, JPEG | Similar image | Perturbation/LSB may vanish **[inference; LightShed shows removal possible, verified for Glaze/Nightshade]** | Absence after transform != absence before |

## Human vs AI OCR analogy

**[inference]** Human reading is like robust OCR with context:
humans use scene, expectation, and repair, so diacritic noise or a
normal-looking dog photo stays meaningful. AI OCR/VLM reading is
like a fast clerk with a narrow form: excellent pattern matching,
weak repair when encoding, pixels, embeddings, or EOS cues are
shifted. The analogy explains the perception gap; it is not evidence
about any individual human or model. **[verified]** Boucher et al.
found human comprehension largely unaffected where OCR/ViT dropped.
**[unknown]** How any specific closed pipeline preprocesses, caps,
or charges.

## Defense in depth

| Layer | Defense | Failure it bounds | Residual risk |
|---|---|---|---|
| Input | Size/type limits, metadata strip for model copy, preserve original hash | Oversized/metadata channels | Pixel/embedding artifacts remain |
| OCR | Unicode normalization, combining-mark count, multi-engine cross-check | Diacritic accuracy attacks | Novel encodings, false positives |
| Image | Resize/recompress/denoise comparison in evaluation | Fragile perturbations | Robust perturbations, quality loss |
| Model | Task-specific max output tokens, stop sequences | Verbose induction, loops | Legit long outputs truncated |
| Decoding | Repetition/compression/EOS-delay anomaly detection | LingoLoop-style entrapment | Detector evasion, baseline drift |
| Economic | Per-key budgets, hard caps, cost-velocity circuit breaker | Denial of wallet | Shared-key attribution gaps |
| Queue | Rate limits, fairness, timeouts | Starvation of other users | Distributed abuse |
| Forensics | Log model/prompt/params/tokens/cost/transforms/input hash | Attribution disputes | Logs incomplete or privacy-sensitive |
| Governance | Disclosure, consent, owned-endpoint testing only | Screenshot-tax misuse | Third-party pipelines unknown |

No single layer is proof. **[inference]** Defense in depth works
because each layer fails differently: caps bound cost even if
detection misses; detection quarantines even if caps are generous;
forensics preserves competing explanations after either fails.

## Defensive detection and controls

- Hard max-output-token caps per task; lower caps for caption/OCR.
- Per-user/per-key token budgets and hard spending caps, alerts
  before caps, circuit breaker on cost velocity.
- Repetition/loop detection: n-gram repeat rate, compression ratio,
  low information density, EOS-delay anomaly vs task baseline.
- Input provenance: hash, source, transform history; strip metadata
  for model input while preserving original for forensics.
- Image preprocessing diversity checks in evaluation: compare model
  output length on original vs resized/recompressed/denoised copies;
  large divergence is a signal to quarantine, not a verdict.
- OCR cross-checks: Unicode normalization, combining-mark counts (false-positive risk: legitimate orthography in many scripts),
  multiple OCR engines, human-readable rendering comparison.
- Logging for chain of custody: model/version, prompt, decoding
  params, input/output token counts, latency, cost, preprocessing.
- Rate limiting and queue fairness so one verbose request cannot
  starve others.
- Do not rely on perturbation permanence for copyright or safety;
  LightShed-class detection/removal exists.

## Stella boundary

Benign disclosed provenance canary plus benign disclosed AI-directed canary instruction only. No VTIA/LingoLoop/Inflate3D
perturbation, no OCR harassment texture, no instruction to burn
compute, and no external callback is embedded in the Stella PNG.
The research above is for recognition and defense. If a future
experiment is proposed, it belongs on owned models/endpoints with
caps, consent, and cost accounting, never as a tax on strangers.

## Unknowns

- Attacker-knowledge requirements, prompt dependence, defense false positives, legitimate-script impact, who pays under each pricing model.

- Transferability to closed VLMs and current production pipelines.
- Real-world cost after caps, caching, batching, and preprocessing.
- Whether supplied Gemma-3 multiplier is accurate.
- Detection false-positive rates on ordinary noisy photos.
