# AI Resume Analyzer & ATS Scoring System

![AI Resume Analyzer Header](https://via.placeholder.com/1200x400/0f172a/ffffff?text=AI+Resume+Analyzer+%26+ATS+Scoring+System)

A modern, production-ready AI application that analyzes resumes against job descriptions using advanced Natural Language Processing (NLP). Designed with a stunning SaaS-style user interface and a robust FastAPI backend.

## 🌟 Features

- **Intelligent Section Parsing**: Automatically extracts structured sections (Education, Experience, Projects, Skills) using Regex and structural heuristics.
- **Weighted Skill Matching**: Not all skills are equal. Our engine weights core languages and ML frameworks higher than auxiliary tools.
- **Semantic Synonym Matching**: Understands that "Machine Learning", "ML", and "Deep Learning" are related, ensuring candidates aren't penalized for using different acronyms.
- **Impact & Readability Scoring**: Analyzes the usage of strong action verbs (e.g., "orchestrated", "scaled") and quantified metrics (e.g., "improved by 40%").
- **Keyword Density Heatmap**: Compares the most frequent terms in the job description against the resume.
- **AI-Powered Summary & Recommendations**: Automatically generates Strengths, Weaknesses, and actionable feedback based on missing skills and structural gaps.
- **Modern SaaS UI**: Built with React, Tailwind CSS, Lucide Icons, and beautiful glassmorphism design principles.
- **Docker Support**: Fully containerized for one-click deployment.

## 🏗️ Architecture & Tech Stack

### Backend
- **Python 3.10+** & **FastAPI** (High-performance async API)
- **SQLAlchemy** & **SQLite** (ORM & Database)
- **Scikit-learn**, **spaCy**, **NLTK** (TF-IDF, Cosine Similarity, NLP processing)
- **pdfplumber**, **python-docx** (File parsing)

### Frontend
- **React 19** & **Vite** (Ultra-fast modern frontend)
- **Tailwind CSS v3** (Utility-first styling, custom SaaS theme)
- **Lucide React** (Beautiful, crisp SVG icons)
- **React Router & Axios** (Navigation & API handling)

## 🚀 Getting Started

### Method 1: Using Docker (Recommended)

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/airesumeanalyzer.git
   cd airesumeanalyzer
   ```

2. Run docker-compose:
   ```bash
   docker-compose up --build
   ```

3. Open your browser:
   - Frontend UI: `http://localhost:5173`
   - Backend Swagger API Docs: `http://localhost:8000/docs`

### Method 2: Local Development

**1. Start the Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**2. Start the Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 🔌 API Endpoints

The backend provides a fully documented REST API via Swagger (`/docs`):
- `POST /api/analyze`: Upload a PDF/DOCX and job description to get a full analysis report.
- `POST /api/rank`: Upload multiple resumes to rank them against a single job description.
- `GET /api/history`: Retrieve past analysis records.

## 📂 Project Structure

```text
airesumeanalyzer/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routes/      # API endpoint definitions
│   │   ├── services/    # Core NLP, Scoring, and Parsing logic
│   │   ├── models/      # SQLAlchemy DB models
│   │   └── database/    # DB connection setup
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/       # React Pages (UploadPage, Dashboard)
│   │   ├── components/  # Reusable UI components (ScoreMeter, DragDrop)
│   │   └── services/    # Axios API integrations
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
└── docker-compose.yml
```

## 🔮 Future Scope

- **LLM Integration**: Replace or augment TF-IDF with OpenAI GPT-4 for deeper contextual understanding.
- **Interview Question Generation**: Automatically generate technical interview questions based on the resume's weak points.
- **Candidate Ranking Dashboard**: A recruiter-focused dashboard to compare 50+ candidates in a tabular format.
- **LinkedIn Integration**: Scrape and analyze LinkedIn profiles alongside PDF resumes.

---
*Built as a showcase for advanced Full Stack AI Engineering.*
