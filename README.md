<div align="center">

# CareerLens AI

### AI-powered resume analysis and job-matching platform

Upload a PDF resume, paste a job description, and get a **match score**, a **skill-gap report**, an **AI summary**, and **actionable recommendations**.

<br>

[![Live Demo](https://img.shields.io/badge/%F0%9F%9A%80_Live_Demo-Open_the_App-16a34a?style=for-the-badge)](https://careerlens-ai-frontend.vercel.app)
[![GitHub](https://img.shields.io/badge/Source_Code-GitHub-181717?style=for-the-badge&logo=github)](https://github.com/tyhan-data/CareerLens-AI)

<br>

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?logo=pydantic&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C)
![Gemini](https://img.shields.io/badge/Gemini-4285F4?logo=googlegemini&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-F55036)
![TiDB](https://img.shields.io/badge/TiDB-DD2D1F)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

</div>

---

## About the Project

Most resumes are judged against a job's listed skills, but candidates rarely know where they fall short. **CareerLens AI** reads a PDF resume, uses LLMs to extract the candidate's profile and the job's requirements as structured data, and compares them with a **hybrid matching engine** (keyword + semantic). The output is a match score, matched and missing skills, an AI-written summary, and prioritized recommendations, all saved in a database.

**Built for:** job seekers, students, and career changers tailoring a resume to a specific job.
## Screenshots

| Home | Resume Upload |
|---|---|
| ![Home](screenshot_and_docs/01-home.png) | ![Upload](screenshot_and_docs/02-resume-upload.png) |

| Match Score | Get Recommendation |
|---|---|
| ![Match score](screenshot_and_docs/03-match-score.png) | ![Get recommendation](screenshot_and_docs/04-get-recommendation.png) |

## Demo Video

See CareerLens AI in action: upload a resume, paste a job description, and get the match score, skill gap, summary, and recommendations.

[![Watch the demo](demo_video/Career-Lens-ai-demo.mp4)](demo_video/Career-Lens-ai-demo.mp4)

> Click the image to watch the demo video.

## Key Highlights

| | |
|---|---|
| 🔀 **Hybrid skill matching** | Keyword matching with a skill-alias dictionary, plus semantic matching with Gemini embeddings and cosine similarity. |
| 🧱 **Structured LLM output** | Every LLM call returns a Pydantic-validated object, not free text. |
| 🔁 **Multi-model fallback** | Gemini and Groq models are chained with LangChain. If one fails, the next takes over. |
| 🧮 **Deterministic scoring** | The score is calculated by code from the matches. The LLM never decides the number. |
| 💡 **Hybrid recommendations** | Rule-based findings (missing info, suggested skills) are combined with LLM-written feedback. |
| 🗄️ **Transactional storage** | SQLAlchemy saves the resume, job, and report in one transaction, with rollback on failure. |
| ⚡ **Generate once, reuse** | Summary and recommendations are created on request, saved, and reused. |
| 🛡️ **Production-minded** | Upload validation, Alembic migrations, `.env` configuration, Docker support. |

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | **Python 3.11** | Backend |
| API | **FastAPI** | REST endpoints, file upload, CORS, dependency injection |
| Validation | **Pydantic** | LLM output schemas, API data, settings |
| ORM | **SQLAlchemy** | Models, relationships, sessions, transactions |
| Database | **TiDB** (MySQL-compatible, via PyMySQL) | Data storage |
| Migrations | **Alembic** | Versioned schema changes |
| PDF | **PyMuPDF** | Text extraction from resumes |
| AI orchestration | **LangChain** | Prompts, chains, structured output, fallbacks |
| LLMs | **Google Gemini**, **Groq** | Extraction, summary, recommendations |
| Embeddings | **Gemini Embeddings** | Semantic skill matching |
| Frontend | **HTML, CSS, JavaScript** | User interface |
| DevOps | **Docker** | Containerized backend |

## Architecture

<div align="center">
<img src="screenshot_and_docs/architecture.svg" alt="CareerLens AI system architecture" width="820">
</div>

| Component | Role |
|---|---|
| **Frontend** | Single page for upload, results, summary, and recommendations |
| **FastAPI backend** | Receives requests, runs the analysis, manages the database transaction |
| **Validation** | Checks file type, size, PDF header, and job description length |
| **PDF extraction** | PyMuPDF reads the text of every page |
| **AI extraction** | LangChain chains call Gemini/Groq and return Pydantic objects |
| **Hybrid matching** | Compares resume skills with job skills and calculates the score |
| **SQLAlchemy + TiDB** | Stores resumes, jobs, and analysis reports |

### How Hybrid Matching Works

1. **Keyword matching.** Skill names are normalized (for example "ML" becomes "machine learning") and compared exactly.
2. **Semantic matching.** Skills that did not match are compared with Gemini embeddings. A cosine similarity of 0.88 or higher counts as a match.
3. **Score.** Matched required skills ÷ total required skills × 100. Preferred skills get a separate score.

### Workflow

1. The user uploads a PDF and a job description.
2. The backend validates the input and extracts the PDF text.
3. LLMs extract structured resume data and job requirements.
4. The hybrid engine calculates the match score and skill gap.
5. Results are saved with SQLAlchemy and returned to the UI.
6. The user generates an AI summary and recommendations on demand.

## Database Design

<div align="center">
<img src="screenshot_and_docs/database.svg" alt="CareerLens AI database design" width="820">
</div>

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/resumes/analyze` | Upload a PDF resume and job description; run the analysis |
| GET | `/api/v1/analyses/{id}` | Get a saved analysis |
| POST | `/api/v1/analyses/{id}/summary` | Generate the resume summary (optional `preferred_model`) |
| POST | `/api/v1/analyses/{id}/recommendations` | Generate recommendations |
| GET | `/api/v1/stats` | Usage statistics |

Interactive docs: `http://localhost:8000/docs`

```bash
curl -X POST http://localhost:8000/api/v1/resumes/analyze \
  -F "file=@resume.pdf" \
  -F "job_title=Machine Learning Engineer" \
  -F "job_description=We need an engineer with Python, PyTorch and SQL..."
```

Rules: PDF only, up to 10 MB, job description 20–5000 characters.


## Project Structure

```text
CareerLens-AI/
├── backend/
│   ├── main.py                    # FastAPI app, routes, CORS, validation, transactions
│   ├── core/
│   │   └── config.py              # pydantic-settings Settings (used by Alembic)
│   ├── database/
│   │   ├── connection.py          # Engine, SessionLocal, Base, get_db()
│   │   └── models.py              # Resume, JobDescription, AnalysisReport
│   ├── schemas/                   # Pydantic models
│   │   ├── resume_schema.py
│   │   ├── job_schema.py
│   │   ├── matching_schema.py
│   │   ├── summary_schema.py
│   │   └── recommendation_schema.py
│   ├── services/                  # Business logic
│   │   ├── pdf_service.py         # PyMuPDF text extraction
│   │   ├── analysis_service.py    # Orchestrates extraction + matching
│   │   ├── extraction_service.py  # LLM resume extraction
│   │   ├── job_services.py        # LLM job requirement extraction
│   │   ├── embedding.py           # Gemini embeddings + cosine similarity
│   │   ├── matching_baseline.py   # Normalization, exact + semantic matching
│   │   ├── matching_score.py      # Scores and skill-gap results
│   │   ├── summary_service.py     # LLM resume summary
│   │   └── recommendation_service.py  # Hybrid recommendations
│   ├── prompts/                   # LangChain prompt templates
│   ├── aliases/skill_aliases.py   # Skill synonym dictionary
│   ├── demo/                      # Sample resume / job data
│   └── test/                      # Manual test scripts (call real services)
├── frontend/
│   └── index.html                 # Single-page UI (HTML, CSS, JS)
├── migrations/                    # Alembic environment and versions
├── screenshots and docs/                   # README images (add your captures here)
├── Dockerfile
├── docker-compose.yaml
├── alembic.ini
├── requirements.txt
├── pyproject.toml

```


## Getting Started

**You need:** Python 3.11, a MySQL-compatible database such as TiDB, a [Gemini API key](https://ai.google.dev/), and a [Groq API key](https://console.groq.com/).

```bash
# 1. Clone
git clone https://github.com/tyhan-data/CareerLens-AI.git
cd CareerLens-AI

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your settings
cp .env.example .env            # Windows: copy .env.example .env

# 5. Create the database tables
alembic upgrade head

# 6. Start the backend
uvicorn backend.main:app --reload --port 8000
```

**Frontend:** serve the `frontend` folder on port 5500 (VS Code Live Server, or `python -m http.server 5500 --directory frontend`) and open `http://localhost:5500`.

> In `frontend/index.html`, set `API_BASE` to `http://localhost:8000` for local use.

### Run with Docker

```bash
docker compose up --build
```

The API runs at `http://localhost:8000`. Set `DOCKER_DATABASE_URL` in `.env` first, and run `alembic upgrade head` once.

## Configuration

Create a `.env` file in the project root:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Database connection, e.g. `mysql+pymysql://user:password@host:4000/careerlens` |
| `GEMINI_API_KEY` | Gemini models and embeddings |
| `GROQ_API_KEY` | Groq models |
| `DOCKER_DATABASE_URL` | Database URL used inside Docker (Docker only) |

Never commit your real `.env` file.



## Engineering Concepts Implemented

| Concept | Where it shows up |
|---|---|
| RESTful API design | Versioned `/api/v1` routes, resource-style paths, proper HTTP status codes. |
| Separation of concerns | Routes (`main.py`), services, schemas, prompts, database layer and aliases live in separate modules. |
| Service layer | `analysis_service`, `extraction_service`, `summary_service`, `recommendation_service` hold the business logic; routes stay thin. |
| ORM and relationships | SQLAlchemy models with one-to-many relationships, indexed foreign keys, cascade deletes. |
| Transactions | `flush()` to obtain IDs, a single `commit()`, and `rollback()` on failure. |
| Dependency injection | `Depends(get_db)` supplies a request-scoped session. |
| Data validation | FastAPI form constraints, manual upload checks, Pydantic schemas for LLM output and responses. |
| Structured LLM output | `with_structured_output(PydanticModel)` for every LLM call; prompts instruct the model to treat resume text as untrusted content. |
| Resilience | `with_fallbacks` across several models; the summary endpoint tries the user's chosen model first. |
| Hybrid AI and rules | LLMs extract and write; deterministic code normalizes, matches and scores. |
| Caching of generated results | Summary and recommendations are stored on the report and reused. |
| Environment-based configuration | Secrets and the DB URL come from `.env`; `.env` is git-ignored. |
| Schema migrations | Alembic migrations track schema changes. |
| Exception handling and logging | Specific `HTTPException`s per failure type, `logger.exception` for unexpected errors. |
| Containerization | Dockerfile and Compose file for the API. |




## Limitations

- The score is based on skills only and depends on how well the LLM extracts them.
- Scanned (image-only) PDFs are not supported.
- There is no login: anyone with an analysis ID can read it. Avoid sensitive data.
- Results are guidance only and do not guarantee interview or hiring outcomes.

## Roadmap

Authentication · Automated tests · CI/CD · OCR for scanned PDFs · Background tasks

## License

No license file is included yet.

## Author

**Mosairul Alam Tyhan**

- GitHub: [github.com/tyhan-data](https://github.com/tyhan-data)
- LinkedIn: [linkedin.com/in/mosairul-alam-tyhan](https://www.linkedin.com/in/mosairul-alam-tyhan/) 

