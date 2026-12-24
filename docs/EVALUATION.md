# Evaluation

Every number here comes from a script in `evals/` and a saved file in `evals/results/`. Intervals are
95% Wilson intervals. "June" is the first version of the project (commit `20f1f51`).

## Method

- A language model (Claude Sonnet) that had not seen the code wrote the questions, in English,
  Hindi and Hinglish. The sets are **synthetic**: tidier than real farmers' messages, with labels that
  no expert has checked.
- Each task has a `dev` set for tuning and a `test` set that was not opened while building.
- Nothing was tuned on test errors. An independent code review with its own example sentences later
  found bugs in the safety rules and the ledger. They were fixed and every test was run again, so the
  final figures are a second look at the test sets, not a first. The search test was run again after two guides
  were reworded and fewer second guides were put in the prompt; the figures below are from the last run.

## Safety check

| Test set, 140 messages | Emergencies caught | False alarms |
|---|---|---|
| June version | 10% (7/70, CI 5-19) | 7% (5/70, CI 3-16) |
| Rules only | 54% (38/70, CI 43-65) | 0% (0/70, CI 0-5) |
| **Rules, then model (the app)** | **100% (70/70, CI 95-100)** | **3% (2/70, CI 1-10)** |

The right category was chosen 94% of the time (66/70). All three languages reached 100%.

The most useful result was a failure. The rules caught 30 of 30 on the first tuning set because they
were written against it. On 132 new phrasings they caught 42%; after more rules, 77%; on the blind
test, 54%. Phrase rules do not generalise to indirect messages, so the model check is needed. Rules
stay because they are instant and still work without the model.

## Search

| Test set | Right guide used (112) | Wrongly refused (112) | Unrelated question refused (38) |
|---|---|---|---|
| Search only | 79% (CI 70-85) | 10% (CI 6-17) | 82% (CI 67-91) |
| **Search, model picks when unsure (the app)** | **87% (CI 79-92)** | **0% (CI 0-3)** | **87% (CI 73-94)** |

With the model: English 94%, Hindi 82%, Hinglish 84%.

**Short questions.** The set above is mostly full sentences. Trying the demo showed that short ones
such as "how often to water wheat" failed: the aliases had "irrigation" but not "water", and the
aphid guide matched because aphids "often start on the field border". A second set of 84 short
everyday questions was written before the fix:

| 84 short questions | Right guide used (60) | Unrelated question refused (24) |
|---|---|---|
| Before | 83% (50/60, CI 72-91) | 50% (12/24, CI 31-69) |
| **After** | **95% (57/60, CI 86-98)** | **88% (21/24, CI 69-96)** |

The fix has two parts. Every guide got everyday English aliases. And search is now trusted only when
a guide's title or aliases match, or at least three words of its text; otherwise the model picks from
the full list of guides or picks none.

One side effect was fixed by rule: the model answered "my plants are dying" with late blight and a
fungicide. A complaint that names no sign is now refused, and both blight guides open with the signs
to check. The scores above did not change.

Read these numbers with care. The aliases were written after seeing which short questions failed. A
first version of the rule lowered the 112-question score to 80%, and the three-word condition was
added after seeing that, though its value was chosen on dev. On the 112 questions the total is
unchanged within noise: English went up (86% to 94%) and Hinglish went down (92% to 84%).

The June version had other guides, so its hit rate cannot be compared. It found nothing for 56% of
the answerable questions and returned a guide for 39% of the unrelated ones.

What changed the result, on dev (45 answerable questions):

| Step | Right guide ranked first |
|---|---|
| BM25 and trigrams fused, with a bug that read "hai" (is) as "hen" | 58% |
| Bug fixed | 76% |
| Example questions indexed, fused | 80% |
| Example questions indexed, BM25 only | **91%** |

Giving the trigram ranking the example questions too brought fusion to 93%, two questions apart from
BM25. That is noise at this size, so the simpler method was kept.

## Answers

**Amounts for the farmer's land.** Asked how much seed 2 acres need, the model once read 2 acres as 2
hectares and said 200 kg; the right figure is about 80 kg. The checks below missed it, because no test
question named an area. Code now works out seed and fertilizer amounts, and the model never sees the
area. A bigha differs between districts, so it is not converted. Doses of chemicals are not worked out.

Two automatic checks on 45 test questions: every number came from the guides (45/45) and the script was
right (45/45). **These checks are not enough.** Claude Sonnet then read each answer against its guide:

| Round | Faithful | Helpful | Language good | Possibly harmful |
|---|---|---|---|---|
| 1. "Answer from the guides", test | 33/45 | 32/45 | 42/45 | 4/45 |
| 2. "Repeat whole sentences", other test questions | 42/45 | 27/45 | 32/45 | 2/45 |
| 3. Hindi guide for Hinglish, ask for the action (the app), dev questions | 38/43 | 34/43 | 41/43 | 2/43 |

The rounds use different questions, and round 2 includes five without a matching guide, so compare them with
care. The usual fault is a dropped condition: the dose is right but "only above 10-15 aphids per
tiller" is missing. Two guides kept the condition and the dose in separate sentences, so after round 3
they were merged into one. The other harmful answer treated frost as late blight, a search error. This
is why the full guide is shown under every answer. One model's reading is not an expert review.

## Ledger

| Test set, 100 sentences | Amount and type right | Silently wrong | Asks the farmer |
|---|---|---|---|
| Model labels every field | 64% (CI 54-73) | 32% (CI 24-42) | 4% |
| **Rules, model fills gaps (the app)** | **66% (CI 56-75)** | **11% (CI 6-19)** | **23%** |

Accuracy is about equal, but the model guesses where the rules leave a blank. Rules scored 92% on dev, so
they were overfitted too. The code review cut silent errors from 16% to 11%: a price with no
clear unit ("5 quintal at 2400") is now asked about instead of guessed. The farmer sees every entry
before it is saved.

## Speech

Seven synthetic clips, one attempt each: phonetic word error rate 4% in English and **85% in Hindi**.
"मेरे बेटे ने कीटनाशक पी लिया है" (my son has drunk pesticide) became "My daughter has given me so much
power." Speech therefore only fills the text box, and the farmer has to check and send it.

## Speed

Apple M5, 34 GB, Gemma 4 E2B Q4_K_M, medians. **Not a phone.**

| | GPU | CPU, 4 threads |
|---|---|---|
| Safety check | 0.42 s | 0.63 s |
| First word after that | 0.10 s | 0.88 s |
| Full answer after that | 1.1 s | 4.1 s |
| Tokens per second | 51.2 | 23.4 |

Search takes under 2 ms. In a container limited to 2 cores, as on the free demo server, the first
word came after 7 to 8 seconds in total and the full answer after 14 to 19 (two questions).

An earlier version of this table was much slower (5.6 s for the safety check on the CPU). Two causes
were fixed: llama-cpp-python read prompts with every core whatever the thread setting, and the long
instructions at the start of each prompt were read again every time. The safety and search tests were
rerun after the fix. No emergency was missed and search did not change. One borderline message ("dukaan
se 1500 ki dawai udhaar li, likh lo") became a second false alarm on the CPU.

## Not measured

Real farmers, field recordings, speed or accuracy on a phone, long conversations, dialects such as Awadhi and Bhojpuri, and
any effect on yield or income. How often a sowing or watering report typed in chat is recognised,
missed or misread is also unmeasured: it has unit tests with written examples only, and nothing is
saved without the farmer's yes.
