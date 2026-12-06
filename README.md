# 📄 Doc Scanner AI

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![CI](https://img.shields.io/badge/GitHub%20Actions-CI passing-2088FF?logo=githubactions&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

Upload any document — invoice, ID, certificate, receipt, contract — and get its **type, extracted fields and a summary in seconds**. No cloud key needed: classification runs on a transparent local heuristic (keyword + regex). An optional `OPENAI_API_KEY` hook is ready for LLM summarisation.

> Inspired by real IT-operations paperwork: invoices, asset certificates and IDs pile up fast — this tool turns them into structured data.

## ✨ Features

- 📤 Upload PDF / image / text via `POST /scan` (multipart)
- 🧠 Document classifier — Invoice / ID Card / Certificate / Receipt / Contract / Other, with confidence
- 🔍 Field extraction — amount, date, email, invoice no, Bangladeshi phone (`01XXXXXXXXX`)
- 📝 Auto-summary (first sentences) + word count
- 🗂️ In-memory document store — `GET /documents`, `GET /documents/{id}`
- 🖥️ CLI — `python scan.py invoice.txt`
- 🐳 Docker + docker-compose ready, GitHub Actions CI (lint + test)

## 🏗️ Architecture

```text
Client / CLI ──► FastAPI (src/main.py) ──► src/classifier.py
                     │                        ├─ classify()  keyword scoring
                     │                        ├─ extract_fields()  regex
                     │                        └─ summarise()  extractive
                     └─► In-memory STORE (dict)
                         Optional: PyMuPDF for real PDFs, OpenAI for LLM summary
```

## 🛠️ Tech Stack

| Layer | Tech |
|---|---|
| API | FastAPI, Uvicorn, Pydantic |
| AI (local) | Rule-based classifier + regex extraction, optional PyMuPDF / OpenAI |
| DevOps | Docker, docker-compose, GitHub Actions |
| Tests | pytest + FastAPI TestClient |

## 🚀 Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn src.main:app --reload
# Open http://localhost:8000/docs
```

CLI:

```bash
python scan.py sample.txt
```

Docker:

```bash
docker build -t doc-scanner-ai .
docker run -p 8000:8000 doc-scanner-ai
# or
docker compose up
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/scan` | Upload a file, returns type/fields/summary |
| `GET` | `/documents` | List scanned documents |
| `GET` | `/documents/{id}` | Get one document |
| `GET` | `/docs` | Swagger UI |

Example:

```bash
curl -F "file=@invoice.txt" http://localhost:8000/scan
# {"id":"a1b2c3d4","filename":"invoice.txt","type":"Invoice","confidence":0.79,
#  "fields":{"amount":"12,500.00","invoice_no":"INV-1024"},"summary":"INVOICE No INV-1024 ..."}
```

## 🖼️ Screenshots

> _Add a screenshot of `/docs` here — `docs/screenshot.png`_

## 📁 Project Structure

```text
doc-scanner-ai/
├── src/
│   ├── main.py          # FastAPI app
│   └── classifier.py    # classify / extract / summarise
├── tests/test_scanner.py
├── scan.py              # CLI
├── Dockerfile  docker-compose.yml  .env.example
└── .github/workflows/ci.yml
```

## 🗺️ Roadmap

- [ ] Real OCR via Tesseract + PyMuPDF for scanned PDFs
- [ ] PostgreSQL persistence + search
- [ ] Optional OpenAI summary when `OPENAI_API_KEY` is set

## 📄 License

MIT — see [LICENSE](LICENSE).

---

Built by **Md Muktadir Rahman** — AI Software Engineer | DevOps · Dhaka, Bangladesh 🇧🇩

## Demo UI

A static demo page is included at `static/index.html`, served by the app at **GET `/ui`**
(e.g. `http://localhost:8000/ui`). It calls only the endpoints already defined in `src/main.py`
and needs no build step or CDN. Full API docs remain at `/docs`.
