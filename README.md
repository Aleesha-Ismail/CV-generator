# CV / Candidate Profile Generator

[![CI](https://github.com/Aleesha-Ismail/CV-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/Aleesha-Ismail/CV-generator/actions/workflows/ci.yml)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Gradio](https://img.shields.io/badge/Gradio-4.x-orange.svg)](https://gradio.app/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A Gradio app that turns a CV (plain text or PDF) into a structured German
**Kandidatenprofil** and a downloadable Word document.

> **Privacy first:** CVs contain personal data. The app binds to `127.0.0.1` and
> Gradio's public share tunnel is **disabled by default**. Do not enable
> `GRADIO_SHARE=true` on a public deployment without authentication, and never
> upload someone else's CV without consent.

## How it works

```text
PDF / text ──► PyMuPDF text extraction
                 │
                 ├─► regex: e-mail + phone
                 ├─► NER (dslim/bert-base-NER): person name
                 ├─► heuristics: experience, education, skills
                 └─► summarizer (distilbart-cnn-12-6)
                 │
                 ▼
        structured profile ──► DOCX (python-docx)
```

- **E-mail and phone** are extracted with regex, which is more reliable than NER
  for contact fields.
- **Names** come from a token-classification NER model, with a first-line
  heuristic as a fallback.
- **Skills** are matched against curated German/IT/language lists.
- Each request writes a **unique** `output/Bewerberprofil_<timestamp>.docx`, so
  concurrent users cannot overwrite each other's file. Files older than one
  hour are cleaned up automatically.

## Features

- Text **or** PDF input
- German candidate-profile template (EKP, SVS, start date, experience, skills)
- Optional references and certificates appended to the profile
- Unique output filenames + automatic cleanup
- Environment-based model and server configuration
- Unit tests for the parsing layer (no Torch required)
- GitHub Actions CI

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The first run downloads the NER and summarization models from Hugging Face
(several hundred MB), so allow a few minutes.

## Run

```bash
python app.py
```

Open http://127.0.0.1:7860.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `NER_MODEL` | `dslim/bert-base-NER` | Token-classification NER model |
| `SUMMARIZATION_MODEL` | `sshleifer/distilbart-cnn-12-6` | Summarization model |
| `GRADIO_SHARE` | `false` | Public Gradio tunnel (keep off for CVs) |
| `GRADIO_SERVER_NAME` | `127.0.0.1` | Bind address |
| `GRADIO_SERVER_PORT` | `7860` | Port |

For German CVs, a German or multilingual NER model can improve name detection:

```bash
NER_MODEL=Davlan/bert-base-multilingual-cased-ner-hrl python app.py
```

## Tests

The parsing tests are pure Python and run without ML dependencies:

```bash
pip install pytest==8.3.4
pytest -q
```

CI also byte-compiles every module to catch syntax errors.

## Project structure

```text
app.py           Gradio UI and request handling
models.py        NER/summarization pipelines and extraction orchestration
parsing.py       Pure-stdlib regex and name heuristics
utils.py         DOCX generation, PDF reading, cleanup helpers
config.py        Model, template, and server settings
tests/           Parsing unit tests
```

## Known limitations

- The DOCX layout targets one German staffing template; other layouts need code changes.
- Scanned PDFs without a text layer are not OCR'd.
- The summarizer is English-trained; German summaries are best-effort.
- Skill levels are rendered as "Advanced" because the source CV rarely states a level.
- PyMuPDF is AGPL-licensed; check the license before redistributing a packaged build.

## License

MIT — see [`LICENSE`](LICENSE).
