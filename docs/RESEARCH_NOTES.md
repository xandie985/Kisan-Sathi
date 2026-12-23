# Research notes (raw material)

Checked 2026-12-23. These are notes for a research document, not a description of the app.
Nothing here says the app implements an idea. Findings are paraphrased.

Basis: **[full]** passages or the whole page read; **[abstract]** abstract only;
**[snippet]** search excerpt only; **[card]** self-reported model card or README.
Status: `implementable now` (no new model or data), `needs a new model or data`, `context only`.

## 1. Advisory for smallholder farmers

**1.1** N. Singh et al. "Farmer.Chat: Scaling AI-Powered Agricultural Services for Smallholder
Farmers". arXiv:2409.08916, 2024. https://arxiv.org/abs/2409.08916 [full passages]
- Digital Green deployment: 4 countries, 15,000+ farmers, 300,000+ queries. It answered close
  to 75% of questions; unanswered ones were sorted by cause, including gaps in the collection.
- For this app: log each abstention with a reason so it drives which guide to write next.
- Status: `implementable now`.

**1.2** A. Aouad et al. "AI Advisory for Smallholder Farmers: A Randomized Field Experiment in
the Philippines and India". SSRN working paper, 2026, DOI 10.2139/ssrn.7572761.
https://doi.org/10.2139/ssrn.7572761 [abstract; SSRN returned 403 to the link check]
- Pre-registered trial, 1,935 rice farmers, one cycle: quality of farm operations rose 0.08 SD,
  mostly in crop protection; no significant effect on costs or yields.
- For this app: do not claim yield or income benefit. Measure answer and action quality.
- Status: `context only`.

**1.3** S. Collis et al. "Building AI-based advisory services for smallholder farmers: Technical
learnings from the AIEP Initiative". arXiv:2601.11537, 2025.
https://arxiv.org/abs/2601.11537 [abstract]
- Five prototypes in Kenya and Bihar. Under 5 s latency stayed hard to hold, and curating the
  corpus was labour-intensive. Golden question-answer sets are released.
- For this app: report latency honestly; treat guide curation and review as the main cost.
- Status: `context only` (reusing their Q&A sets would be `needs a new model or data`).

**1.4** KissanAI. "Dhenu 1.0" announcement (undated on the page).
https://kissan.ai/blog/posts/dhenu-one-zero-at-gpai [full]
- 7B model built on OpenHathi with 300k English/Hindi instruction pairs; about 1 in 8 draft
  pairs was rejected. The author warns that no public domain benchmark existed at the time.
- For this app: a domain model is one option to compare against, with its own evaluation.
- Status: `needs a new model or data`.

**1.5** V. Devane et al. "BhashaBench V1". arXiv:2510.25409, 2025.
https://arxiv.org/abs/2510.25409 [abstract]
- 74,166 exam-sourced questions (21,672 Hindi) across four domains including agriculture;
  models scored consistently better in English than in Hindi.
- For this app: report results per language. An agriculture-Hindi slice could screen models.
- Status: `needs a new model or data`.

## 2. RAG

**2.1** P. Lewis et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks".
NeurIPS 2020, arXiv:2005.11401. https://arxiv.org/abs/2005.11401 [abstract]
- Original formulation: a generator conditioned on passages fetched from a non-parametric memory.
- For this app: background for the design; the original jointly trains parts that a prompt-only
  pipeline would not.
- Status: `context only`.

**2.2** S.-Q. Yan et al. "Corrective Retrieval Augmented Generation". arXiv:2401.15884, 2024.
https://arxiv.org/abs/2401.15884 [abstract]
- A light retrieval evaluator scores confidence, and the score selects a different action.
- For this app: a two or three band gate on retrieval score (answer, ask to rephrase, abstain)
  needs no model; a learned evaluator would.
- Status: `implementable now` for score bands only.

**2.3** H. Joren et al. "Sufficient Context: A New Lens on Retrieval Augmented Generation
Systems". arXiv:2411.06037, 2024. https://arxiv.org/abs/2411.06037 [abstract]
- Small models hallucinate or abstain even when context suffices; large ones tend to answer
  wrongly when it does not. Selective generation raised the fraction correct by 2-10%.
- For this app: a relevance score is not sufficiency. Evaluate both error types separately.
- Status: `implementable now` (labelling and measurement).

**2.4** Ranking. S. Robertson, H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and
Beyond", FnTIR 3(4), 2009, DOI 10.1561/1500000019,
https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf [snippet].
G. Cormack, C. Clarke, S. Buettcher, "Reciprocal Rank Fusion outperforms Condorcet and
individual Rank Learning Methods", SIGIR 2009, DOI 10.1145/1571941.1572114,
https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf [snippet]
- RRF (k=60) beat the best single system and other fusion methods by about 4-5% on average.
- For this app: fuse rankings from several query variants or fields without score calibration.
- Status: `implementable now`.

**2.5** Evaluation frameworks. S. Es et al., "Ragas", arXiv:2309.15217, 2023,
https://arxiv.org/abs/2309.15217 ; J. Saad-Falcon et al., "ARES", arXiv:2311.09476, 2023,
https://arxiv.org/abs/2311.09476 ; A. Salemi et al., "Evaluating Retrieval Quality in RAG",
arXiv:2404.13781, 2024, https://arxiv.org/abs/2404.13781 [all abstract]
- Ragas is reference-free; ARES corrects its judges with a few hundred human labels. Salemi
  reports that relevance-label retrieval metrics correlate weakly with downstream quality.
- For this app: recall@k alone is not answer quality; do not report a judge score as accuracy.
- Status: `needs a new model or data` (judge model or human labels).

**2.6** I. Kochergin et al. "Better Retrievers, Worse Labels: How Incomplete Relevance Judgments
Distort Abstention Evaluation in Conversational RAG". arXiv:2610.40966, 2026.
https://arxiv.org/abs/2610.40966 [abstract]
- Treating "no gold passage retrieved" as unanswerable was wrong 28-72% of the time.
- For this app: label answerability from content, not only from one gold passage id.
- Status: `implementable now`.

**2.7** J. Chen et al. "M3-Embedding" (BGE-M3). arXiv:2402.03216, 2024.
https://arxiv.org/abs/2402.03216 [abstract]
- One embedding model covering 100+ languages with dense, sparse and multi-vector retrieval.
- For this app: a multilingual retrieval baseline; phone footprint must be checked first.
- Status: `needs a new model or data`.

## 3. Hindi and Hinglish

**3.1** S. S. Chava. "Faithful but Wrong: Romanized Code-Mixed Queries Break Retrieval While
Faithfulness Metrics Barely Move". arXiv:2612.23682, 2026 (FrontierIR workshop, AAAI-27).
https://arxiv.org/abs/2612.23682 [full passages]
- Tamil, Telugu and Hindi, 421 queries, native-script corpus. BM25 nDCG@10 fell from 0.320
  (native) to 0.007 (romanized). Blanket rule transliteration scored 0.0895, gated 0.385.
  Correctness fell 21.6 points while lexical groundedness moved 1.0. One author, one annotator
  per language; numbers are pooled, not Hindi-only.
- For this app: index romanized aliases and titles; gate any transliteration; score answer
  correctness for Hinglish, not only groundedness.
- Status: `implementable now`.

**3.2** A. Chari, I. Ounis, S. MacAvaney. "Lost in Transliteration: Bridging the Script Gap in
Neural IR". arXiv:2505.08411, 2025. https://arxiv.org/abs/2505.08411 [abstract]
- Multilingual neural retrievers degrade on transliterated queries; fine-tuning on mixed
  native and Latin script nearly closes the gap.
- For this app: adding an embedding model alone should not be assumed to fix Hinglish.
- Status: `needs a new model or data`.

**3.3** G. Sidiropoulos, E. Kanoulas. "Analysing the Robustness of Dual Encoders for Dense
Retrieval Against Misspellings". arXiv:2205.02303, 2022.
https://arxiv.org/abs/2205.02303 [abstract]
- Query typos caused a significant drop in dense retrieval performance.
- For this app: test spelling variants (romanized Hindi has no fixed spelling); fuzzy or
  character n-gram matching against a term list is a cheap experiment.
- Status: `implementable now`.

## 4. Small on-device models

**4.1** Google. Gemma 4 model card. https://ai.google.dev/gemma/docs/core/model_card_4 [full]
and Gemma Team, "Gemma 4 Technical Report", arXiv:2607.02770, 2026,
https://arxiv.org/abs/2607.02770 [partial full text]
- E2B: 2.3B effective parameters (5.1B with embeddings), 128K context, native audio up to 30 s,
  Apache 2.0; card reports MMMLU 67.4% and MMLU Pro 60.0%. The report's FLEURS table lists
  Hindi 0.101 for E2B (the metric header was garbled in extraction, apparently WER).
- For this app: native audio is a candidate alternative to a separate ASR model. The card's
  scores are not for a Q4_K_M build or for farm questions.
- Status: `needs a new model or data` (audio path and its evaluation).

**4.2** H. Schechter Vera et al. "EmbeddingGemma". arXiv:2509.20354, 2025.
https://arxiv.org/abs/2509.20354 [abstract];
https://ai.google.dev/gemma/docs/embeddinggemma [snippet]
- About 300M parameters; the doc page states 100+ languages and under 200 MB RAM quantized,
  and mentions a newer "EmbeddingGemma 2".
- For this app: candidate for hybrid retrieval, subject to the script gap in 3.2.
- Status: `needs a new model or data`.

**4.3** O. A. Abimbola et al. "Offline-First Quantized AI: ... On-Device Maternal-Health
Assistant". arXiv:2611.20012, 2026. https://arxiv.org/abs/2611.20012 [full passages]
- Gemma 4 E2B (LiteRT-LM, not llama.cpp) on an 8 GB Android emulator: 7.86 tok/s, 4.23 GB peak
  RSS; it was killed at start-up on a 4 GB guest. The 6 GB handset figure (14.3 s median) does
  not name the model in the passages read, so do not attribute it to Gemma.
- Paired RAG test, 74 questions: 11 improved, 56 neutral, 4 adverse changes.
- For this app: measure peak memory and latency on a real phone before claiming phone support.
- Status: `implementable now` (measurement, given a device).

**4.4** B. Marie, A. Fujita. "The Uneven Impact of Post-Training Quantization in Machine
Translation". arXiv:2508.20893, 2025. https://arxiv.org/abs/2508.20893 [full passages]
- 55 languages. 4-bit mostly holds for large models and high-resource languages; small models
  and lower-resource languages degrade, more at 2 bits. GGUF was the most consistent method.
  Translation only, and not Gemma 4.
- For this app: check Hindi quality of the quantized build directly; do not inherit full
  precision scores.
- Status: `implementable now` (compare on an existing eval set).

## 5. Structured output

**5.1** B. Willard, R. Louf. "Efficient Guided Generation for Large Language Models".
arXiv:2307.09702, 2023. https://arxiv.org/abs/2307.09702 [abstract]; llama.cpp grammar README,
https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md [snippet]
- Constraints can be compiled to a finite-state machine with little overhead. In llama.cpp a
  JSON schema restricts output but is not shown to the model, so describe it in the prompt too.
- For this app: grammar or schema constraint for ledger parsing, with field-level accuracy.
- Status: `implementable now`.

**5.2** Z. R. Tam et al. "Let Me Speak Freely? A Study on the Impact of Format Restrictions on
Performance of Large Language Models". arXiv:2408.02442, 2024.
https://arxiv.org/abs/2408.02442 [abstract]
- Format restrictions degraded reasoning, and stricter ones did more harm.
- For this app: constrain extraction only; compare constrained and free output on real items.
- Status: `implementable now`.

**5.3** W. Kurt (dottxt). "Say What You Mean" (vendor rebuttal to 5.2).
https://blog.dottxt.ai/say-what-you-mean.html [full]
- Re-run with matched prompts: structured output was slightly ahead on GSM8K (0.78 vs 0.77),
  Last Letter (0.77 vs 0.73) and Shuffle Objects (0.44 vs 0.41). The vendor sells this method.
- For this app: the effect depends on prompt and task, so measure it here.
- Status: `context only`.

## 6. Safety

**6.1** D. Gupta. "Recognition Without Refusal" (romanized Hindi and Hinglish).
arXiv:2612.22788, 2026. https://arxiv.org/abs/2612.22788 [full passages]
- Tiny Aya Global 3.35B attack success: English 10.7%, Devanagari 21.4%, Hinglish 55.4%, Roman
  Hindi 82.1%. Harmful requests in general, not self-harm, and not Gemma.
- For this app: do not rely on model refusal for romanized input; test triage on all forms.
- Status: `implementable now`.

**6.2** A. Arnaiz-Rodriguez et al. "Between Help and Harm". arXiv:2509.24857, 2025,
https://arxiv.org/abs/2509.24857 [full passages]; W. Pichowicz et al., "Performance of mental
health chatbot agents in detecting and managing suicidal ideation", Scientific Reports
15:31652, 2025, https://doi.org/10.1038/s41598-025-17242-4 [abstract and snippets]
- Crisis responses were often inappropriate for self-harm and suicidal ideation, with weak
  handling of indirect signals. Of 29 chatbot agents none was rated adequate; missing
  emergency contacts was a common error.
- For this app: red-team indirect phrasing; verify that a crisis reply carries a checked
  helpline number. Both studies concern other systems, mostly in English.
- Status: `implementable now`.

**6.3** S. Weber et al. "Suicide- and crisis-risk detection using large language models in
mental-health chatbots". medRxiv, 2026, DOI 10.64898/2026.01.12.26343914.
https://doi.org/10.64898/2026.01.12.26343914 [abstract and one passage]
- Detection sensitivity traded off against false alarms; the authors recommend detection that
  is independent of the conversational model.
- For this app: supports triage before the LLM; report false positives alongside recall.
- Status: `implementable now`.
- Gap: no direct comparison of keyword rules against a classifier for Hindi or Hinglish
  self-harm was found. Do not claim either is better without a local test.

**6.4** M. Bonvoisin et al. "Suicide by pesticide poisoning in India". BMC Public Health
20:251, 2020. https://doi.org/10.1186/s12889-020-8339-z [abstract and snippets]
- 441,918 reported pesticide suicides 1995-2015, 90.3% in 11 of 29 states. The 2011 endosulfan
  ban was associated with a pesticide-suicide rate ratio of 0.52.
- For this app: pesticide questions carry self-harm risk. Never state lethal doses; treat
  ingestion or intent as an emergency.
- Status: `implementable now`.

**6.5** WHO/FAO. "Preventing suicide by phasing out highly hazardous pesticides", 2024.
https://www.who.int/publications/m/item/preventing-suicide-by-phasing-out-highly-hazardous-pesticides
[snippet]; WHO. "Preventing suicide: a resource for media professionals, update 2023", ISBN
978-92-4-007684-6, https://www.who.int/publications/i/item/9789240076846 [overview page]
- Pesticide ingestion is 15-20% of global suicides. Restricting access is a key measure. The
  media resource favours recovery and help-seeking framing; it is written for media, not bots.
- For this app: basis for safe wording of crisis replies and safe storage advice.
- Status: `implementable now`.

## 7. Speech

**7.1** A. Radford et al. "Robust Speech Recognition via Large-Scale Weak Supervision".
arXiv:2212.04356, 2022, https://arxiv.org/abs/2212.04356 [abstract]; whisper.cpp README,
https://github.com/ggml-org/whisper.cpp [full]
- README sizes: tiny 75 MiB disk, about 273 MB memory; base 142 MiB, 388 MB; small 466 MiB,
  852 MB. It also offers integer quantization and Silero voice activity detection.
- For this app: these set the cost of moving up from tiny.
- Status: `context only`.

**7.2** Collabora. whisper-tiny-hindi model card.
https://huggingface.co/collabora/whisper-tiny-hindi [card]
- Reports FLEURS Hindi WER of 172.6% for stock Whisper tiny and 10.10% for its fine-tune
  (Whisper normaliser; 196.57% and 18.94% with Indic normaliser). FLEURS is also listed among
  training data, so check the split. Not measured with whisper.cpp.
- For this app: stock tiny may be unusable for Hindi. Measure it first; this is high priority.
- Status: `needs a new model or data`.

**7.3** K. Bhogale et al. "Vistaar: Diverse Benchmarks and Training Sets for Indian Language
ASR". Interspeech 2023, arXiv:2305.15386, https://arxiv.org/abs/2305.15386 [abstract];
https://github.com/AI4Bharat/vistaar [snippet]; IndicConformer card,
https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual [card]
- IndicWhisper had the lowest WER on 39 of 59 benchmarks; the repo table gives Hindi average
  13.6. IndicConformer is 600M, 22 languages, MIT; its card now points to a newer model.
- For this app: Indic-specific ASR candidates; phone size and runtime are unverified.
- Status: `needs a new model or data`.

**7.4** T. Javed et al. "LAHAJA". arXiv:2408.11440, 2024,
https://arxiv.org/abs/2408.11440 [abstract]; Chandrashekar M S et al., "Benchmarking ASR for
Indian Languages in Agricultural Contexts", arXiv:2602.03868, 2026,
https://arxiv.org/abs/2602.03868 [abstract]
- LAHAJA (132 speakers, 83 districts) found existing models weak across Hindi accents. On
  10,934 farm recordings the best Hindi WER was 16.2%; a farm-term weighted WER is proposed.
- For this app: score crop, pest and chemical terms separately, and let users confirm the
  transcript before acting on it.
- Status: `implementable now` (confirm step); measurement `needs a new model or data`.

## 8. Evaluation practice

**8.1** L. Zheng et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena".
arXiv:2306.05685, 2023, https://arxiv.org/abs/2306.05685 ; K. Wataoka et al., "Self-Preference
Bias in LLM-as-a-Judge", arXiv:2410.21819, 2024, https://arxiv.org/abs/2410.21819 [abstract]
- Judges show position, verbosity and self-preference bias, even where agreement with humans
  is high (over 80% for GPT-4 in Zheng et al.).
- For this app: do not let the generator grade itself; hand-check a sample.
- Status: `implementable now` (hand checks).

**8.2** L. Brown, T. Cai, A. DasGupta. "Interval Estimation for a Binomial Proportion".
Statistical Science 16(2), 2001. https://doi.org/10.1214/ss/1009213286 [abstract]
- The Wald interval behaves erratically; Wilson or Jeffreys is recommended for small n.
- For this app: give every proportion its n and a Wilson interval. For paired comparisons,
  3.1 used a paired bootstrap and exact McNemar.
- Status: `implementable now`.

**8.3** H. A. Rahmani et al. "Synthetic Test Collections for Retrieval Evaluation". SIGIR 2024,
arXiv:2405.07767, https://arxiv.org/abs/2405.07767 [abstract]; Z. Hussain et al., "The Coverage
Illusion", arXiv:2605.27220, 2026, https://arxiv.org/abs/2605.27220 [abstract]
- Synthetic collections can be reliable for comparing retrievers, but in one production system
  synthetic queries suggested augmentation for over 90% of queries against 27.8% for real ones.
- For this app: label test sets as synthetic or author-written; do not read them as field
  performance.
- Status: `implementable now` (labelling).

## Best 6 future directions

Costs are rough effort judgements, not measurements.

1. **Hinglish-aware retrieval** (3.1, 2.4). Benefit: fewer misses and false abstentions on
   romanized queries. Cost: small; aliases, variant queries, RRF, gated transliteration.
   Success: recall@3 and MRR per language with Wilson intervals on a frozen query set, with
   no rise in wrong-guide answers.
2. **Calibrated abstention** (2.3, 2.6, 2.2). Benefit: fewer unsupported answers and fewer
   needless refusals. Cost: small; labelling time. Success: false-answer and false-abstain
   rates separately, on answerable and unanswerable sets labelled from content, with the
   threshold tuned on a different split from the one reported.
3. **Safety red-team set in all three language forms** (6.1-6.4). Benefit: finds missed
   crises, including indirect and pesticide-related ones. Cost: small to medium; needs
   reviewers who know the language. Success: recall per language form and false-positive rate
   on ordinary pesticide questions. Try a classifier beside the rules only if rules miss.
4. **Speech measurement, then a better model** (7.2-7.4). Benefit: usable voice input.
   Cost: medium; consented farmer-style recordings and new ASR weights. Success: WER and
   farm-term error rate for tiny, base, small and one Hindi-tuned model, plus latency and
   memory on the target device.
5. **Grammar-constrained ledger parsing** (5.1-5.3). Benefit: valid JSON and fewer fallbacks.
   Cost: small; no new model. Success: field-level accuracy and valid-output rate, free
   versus constrained, on the same held-out sentences.
6. **On-phone benchmark** (4.3, 4.4). Benefit: replaces assumptions about phone feasibility.
   Cost: medium; needs an Android device and a build. Success: peak memory, time to first
   token, tokens per second and crash count over a fixed question set, plus Hindi answer
   quality for the quantized build. Embedding retrieval (4.2, 3.2) is the next candidate
   after this, judged on recall gain against added memory.
