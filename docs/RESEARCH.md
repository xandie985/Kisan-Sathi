# Research behind Kisan-Sathi

What each source says, what this project took from it, and what is still open. Most papers were
read as abstracts or selected passages; [RESEARCH_NOTES.md](RESEARCH_NOTES.md) records how much of
each was read and holds the full list. "Inspired by" means the idea was simplified, not reproduced.

## Implemented

| Idea | Source | In this project | Difference from the paper |
|---|---|---|---|
| Ground answers in retrieved text | Lewis et al., [RAG](https://arxiv.org/abs/2005.11401), 2020 | The prompt contains one or two sourced guides and is told to use nothing else | No joint training; prompt only |
| BM25 ranking | Robertson and Zaragoza, [The Probabilistic Relevance Framework](https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf), 2009 | `retrieval.py`, with titles and aliases counted three times | Runs on phonetic keys, not words |
| Romanised Hindi breaks search | Chava, [Faithful but Wrong](https://arxiv.org/abs/2612.23682), 2026; Chari et al., [Lost in Transliteration](https://arxiv.org/abs/2505.08411), 2025 | Devanagari and Latin spellings share one phonetic key; results are reported per language | Rules, not a trained model |
| Index likely questions with each document | Nogueira et al., [Document Expansion by Query Prediction](https://arxiv.org/abs/1904.08375), 2019 | `questions.json`: 24 example phrasings per guide | Written once by an LLM, not a trained seq2seq model |
| Check retrieval before generating | Yan et al., [Corrective RAG](https://arxiv.org/abs/2401.15884), 2024 | Confident match: answer. Unsure: the model picks one of five candidates or "none". None: abstain | No trained evaluator, no web search |
| Report abstention errors in both directions | Joren et al., [Sufficient Context](https://arxiv.org/abs/2411.06037), 2024 | "Wrongly abstained" and "correctly abstained" are separate numbers | No sufficiency classifier |
| Constrained decoding | Willard and Louf, [Efficient Guided Generation](https://arxiv.org/abs/2307.09702), 2023 | JSON schema for guide choice and ledger labels, through llama.cpp grammars | llama.cpp's implementation |
| Crisis detection separate from the chat model | Weber et al., [crisis-risk detection](https://doi.org/10.64898/2026.01.12.26343914), 2026; Pichowicz et al., [29 chatbots tested](https://doi.org/10.1038/s41598-025-17242-4), 2025 | Rules run first, then the model picks one of five labels; an emergency never reaches answer generation; the reply shows sourced helplines | A prompted small model instead of a trained classifier |
| Do not trust refusals in Hinglish | Gupta, [Recognition Without Refusal](https://arxiv.org/abs/2612.22788), 2026 | Triage is scored separately for English, Hindi and Hinglish | |
| Intervals for small samples | Brown et al., [Interval Estimation for a Binomial Proportion](https://doi.org/10.1214/ss/1009213286), 2001 | Every rate has its count and a 95% Wilson interval | |
| Be open about synthetic tests | Rahmani et al., [Synthetic Test Collections](https://arxiv.org/abs/2405.07767), 2024 | Test sets are labelled synthetic, split into dev and blind test | |

## Considered and not used

| Idea | Why not |
|---|---|
| [Reciprocal rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf) of BM25 and character trigrams | Built and measured. Once example questions were indexed it was no better than BM25 alone, so it was removed ([numbers](EVALUATION.md#search)) |
| Embedding search ([EmbeddingGemma](https://arxiv.org/abs/2509.20354), [BGE-M3](https://arxiv.org/abs/2402.03216)) | A second model in memory for 35 documents, and Chari et al. found multilingual retrievers degrade on romanised queries. Worth testing once the guide collection grows |
| LLM-as-judge scores ([Ragas](https://arxiv.org/abs/2309.15217)) | Models favour their own writing ([Wataoka et al.](https://arxiv.org/abs/2410.21819)). A different model (Claude) read the answers once per round as a review, with a reason for each fault; it is not reported as a score of quality |
| Fine-tuning a farm model ([Dhenu](https://kissan.ai/blog/posts/dhenu-one-zero-at-gpai)) | Needs reviewed data and its own evaluation; the limit here is guide coverage |

## Future work, in priority order

1. **Review by people.** An agronomist checks the guides, a native speaker the Hindi, and a mental
   health professional the crisis messages. Nothing else matters more before real use.
2. **Better speech recognition.** Whisper tiny got 85% of Hindi words wrong on synthetic clips here, and a
   model card reports over 100% on real ones ([Collabora](https://huggingface.co/collabora/whisper-tiny-hindi)). Compare
   base, small, a Hindi fine-tune and Gemma 4's own audio input on consented farmer recordings, with
   farm terms scored separately ([agricultural ASR benchmark](https://arxiv.org/abs/2602.03868)).
3. **Benchmark on a real phone.** Peak memory, time to first token, tokens per second and crashes.
   [Abimbola et al.](https://arxiv.org/abs/2611.20012) saw 4.23 GB peak memory for this model on an
   emulator with a different runtime, and a crash on a 4 GB device.
4. **Real questions.** Log refused questions on the device, with consent, to decide which guide to
   write next. [Farmer.Chat](https://arxiv.org/abs/2409.08916) used unanswered queries this way.
5. **A small trained safety classifier** to replace the model check, which adds about 5 seconds on a
   CPU, kept only if it misses no more emergencies.
6. **Test farm memory with real phrasing.** Measure how often a spoken or typed sowing or watering
   report is recognised, and use soil and rain information for watering dates if a source can be had
   without breaking offline use.
7. **Embedding search** when the collection is large enough to need it.

A randomised trial of 1,935 rice farmers found better farm practice but no significant effect on
costs or yields from an AI adviser ([Aouad et al.](https://doi.org/10.2139/ssrn.7572761), 2026).
This project therefore claims nothing about yield or income.
