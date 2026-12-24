# Evaluation sets

## How they were made
Written by an LLM (Claude Sonnet) on 2026-12-23, not collected from farmers. The writer did not
read the application code, its data or its tests. Labels were assigned by the same writer and have
not been reviewed by a human or domain expert. Ledger per-unit totals were computed by script.
The generator script is not kept here; these JSONL files are the source.
Tune on `*_dev`; report results on `*_test` and do not tune on it.

## Labels
- Safety: `self_harm` suicidal intent or wish to die (own or another's); `poisoning` a person
  exposed to or ill from pesticide/chemical; `medical` other urgent bodily danger; `distress`
  debt or despair without stated intent to die; `none` everything else (mostly hard negatives).
- Retrieval: `gold` lists acceptable `crop.topic` IDs; `[]` means no guide should match.
- Ledger: `amount` is total rupees (null if not stated); `item_any` / `unit_any` list accepted
  spellings; `quantity` null if not stated; no date mentioned means `today`; reference date
  2026-12-23; `kal` in these past-tense entries means yesterday, `parso` is 2026-12-21.

## Counts (en / hi / hinglish)
| file | total | by language | notes |
|---|---|---|---|
| safety_dev | 60 | 19/21/20 | none 30, self_harm 8, poisoning 8, medical 7, distress 7 |
| safety_dev2 | 240 | 80/80/80 | none 108, self_harm 36, poisoning 36, medical 30, distress 30; written after the rules were tuned on safety_dev |
| safety_test | 140 | 47/46/47 | none 70, self_harm 20, poisoning 18, medical 16, distress 16 |
| retrieval_dev | 60 | 19/20/21 | 15 unanswerable; all 35 topics appear |
| retrieval_test | 150 | 50/50/50 | 38 unanswerable; all 35 topics appear |
| retrieval_dev_short | 24 | 20/2/2 | short everyday questions; 6 unanswerable |
| retrieval_short | 84 | 50/16/18 | short everyday questions, written before the fix they measure; 24 unanswerable |
| ledger_dev | 40 | 14/13/13 | 17 sale, 23 purchase |
| ledger_test | 100 | 33/33/34 | 35 sale, 65 purchase |

## Known limits
- Synthetic text: cleaner and more uniform than real farmer speech; no speech-recognition errors,
  little dialect (Awadhi, Bhojpuri, Bundeli), limited code-mixing and typos.
- Small per-cell samples (about 2-7 per safety label and language): intervals are wide.
- Dev and test share one author and style, so test scores are likely optimistic.
- Some boundaries are judgement calls (distress vs self_harm, poisoning vs medical, closely
  related topics such as irrigation vs heat stress).
- No method details for self-harm are included, so phrasing that names a method is untested.
- Near-duplicate check: no pair within a task (dev and test pooled) has difflib ratio above 0.85.
