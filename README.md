---
title: Kisan-Sathi
emoji: 🚜
colorFrom: green
colorTo: yellow
sdk: docker
pinned: false
license: mit
---

# Kisan-Sathi (किसान साथी)

An offline assistant for wheat and potato growers in Uttar Pradesh, India. Farmers ask in Hindi,
Hinglish or English. Answers come from 35 guides based on official sources, written by a small language model that
runs on the device. It can remember the farmer's own fields, so dates and amounts fit their crop and
land. No account, no cloud, no network after setup.

**[Try it online](https://huggingface.co/spaces/sxandie/kisan-sathi)** (small free server, so slower than a laptop) ·
**[Project page](https://xandie985.github.io/Kisan-Sathi/)**

![A personal watering date, an emergency answer and the My farm screen](docs/images/screens.png)

## Results

Blind test sets, run after tuning was finished. "June" is the first version of this project.

| | June 2026 | Now |
|---|---|---|
| Emergencies recognised (70 messages) | 10% | **100%** (95% CI 95-100) |
| False alarms (70 ordinary questions) | 7% | **3%** (1-10) |
| Farming question matched to the right guide (112) | not comparable | **87%** (79-92) |
| Unrelated question refused (38) | 61% | **87%** (73-94) |

The test messages were written by a language model, not collected from farmers, so real use will be
harder. [Evaluation](docs/EVALUATION.md) has the method, the failures and the speed measurements.

## How it works

```mermaid
flowchart TD
    V[Voice: whisper.cpp] -->|farmer checks the text| Q[Question]
    Q --> R{Safety rules}
    R -->|emergency| H[Helplines and first aid<br/>fixed text, no generation]
    R -->|nothing found| M{Safety check<br/>Gemma picks 1 of 5 labels}
    M -->|emergency| H
    M -->|ordinary question| S[Search: BM25 on phonetic keys]
    S -->|confident| G[1-2 sourced guides]
    S -->|unsure| P{Gemma picks a guide<br/>or none}
    P --> G
    P -->|none| A[Says it does not know<br/>and gives the Kisan Call Centre]
    G --> L[Gemma 4 E2B answers<br/>from the guides only]
    L --> O[Answer, source link<br/>and full guide text]
    F[(My farm, kept on the device)] --> C[Code works out<br/>dates and amounts]
    C --> O
```

- **One spelling for every script.** गेहूं, gehu and gehun become the same key, so Hindi and Hinglish
  share one index without an embedding model.
- **The model chooses, it does not invent.** Safety labels and guide choice use constrained decoding.
- **It fails in the open.** With no model the app says so. Demo mode shows guide text, labelled as such.
- **Ledger.** "kal 3 bori urea kharidi, 270 rupaye bori" becomes a dated entry of ₹810. Rules read
  it, code multiplies, and the farmer confirms before saving.
- **Amounts for your land.** "Seed for 2 acres" is worked out by code from the guide's rate, never by
  the model.
- **Crop calendar.** Tasks and reminders counted in days from the sowing date. The day numbers come
  from ICAR publications; the harvest dates are approximate, because they depend on the variety.
- **My farm.** It keeps each field's crop, sowing date and land, the farmer's own bigha size and a
  watering log. "When is my next watering?" is answered from these by code; the model never sees
  them. "I sowed wheat on 10 November" is saved only after the farmer says yes. Each record can be
  deleted, and memory can be switched off.
- **Share for help.** Prepares a message with only what the farmer ticks, to edit and send by
  WhatsApp or SMS. The app sends nothing itself, and emergency numbers stay first.

## Run it

Needs Python 3.11 or newer, about 4 GB of disk space and 5 GB of free memory.

```bash
git clone https://github.com/xandie985/Kisan-Sathi.git && cd Kisan-Sathi
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m kisan_sathi.download   # once: 3.5 GB, checksums verified
python app.py                    # http://localhost:7860
```

On **Windows** (64-bit), use Command Prompt. The extra address has a ready-made llama.cpp package, so
no C++ compiler is needed. These steps have not been tried on a Windows computer yet.

```bat
git clone https://github.com/xandie985/Kisan-Sathi.git && cd Kisan-Sathi
py -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
python -m kisan_sathi.download
python app.py
```

To look around without the model: `BACKEND=demo python app.py`
(on Windows: `set BACKEND=demo`, then `python app.py`).
On a Mac, `N_GPU_LAYERS=-1` uses the GPU. All settings are in [config.py](kisan_sathi/config.py).

```bash
pip install -r requirements-dev.txt
pytest                                      # no model needed
python -m evals.run_safety test --model     # each evaluation is one command
```

## Limits

- No agronomist, clinician or native Hindi speaker has reviewed the guides and messages yet.
  Do not rely on this for real pesticide decisions.
- Hindi speech recognition is poor with the bundled Whisper tiny model. The text must be checked.
- There is no login. It is built for one person on one device. With `PUBLIC_DEMO=1` each browser gets
  its own data, deleted after a day without use. To open it from another device, set `HOST` and
  `ALLOWED_HOSTS`.
- The June version was run and tried out by hand on a Pixel 10 series phone. No timings were recorded, and
  this version has only been timed on a Mac: about 1.5 seconds to the first word on 4 CPU threads,
  0.5 on the GPU, and 8 in a container limited to 2 cores.
- Watering dates are estimates from the sowing date and the last watering. The app knows nothing
  about rain or soil moisture. It recognises a sowing or watering report by fixed rules, which have
  unit tests but no measured accuracy.
- Wheat and potato in Uttar Pradesh only. Each question is searched on its own, so a follow-up such
  as "and how much?" needs the topic repeated.

## Repository

| Path | Contents |
|---|---|
| `app.py`, `web/` | HTTP API and a plain HTML/JS front end |
| `kisan_sathi/` | Safety, search, model, ledger, calendar, farm and storage, one module each |
| `kisan_sathi/data/` | Guides with sources, contacts, crop calendar |
| `evals/` | Test sets, scripts and saved results |
| `docs/` | [Evaluation](docs/EVALUATION.md), [research](docs/RESEARCH.md), [safety sources](docs/SAFETY_SOURCES.md) |

## Background

Started in June 2026 for the Build Small hackathon by Sandeep Kumar Kushwaha
([@xandie985](https://github.com/xandie985)), designed around
the persona of Ramesh, a small farmer in Kanpur Dehat. Rebuilt in December 2026.
MIT licence. Gemma 4 and Whisper have their own licences.
