# 🧠 Personality Analyzer API

An End-to-End NLP-based Personality Analysis API built using FastAPI.
It analyzes unstructured PDF resumes and predicts personality traits using the Big Five (OCEAN) model.

---

## 🚀 Features

- PDF Resume Upload
- NLP Processing using spaCy
- Big Five Personality Scoring (OCEAN)
- Career Role Recommendations
- Dockerized for easy deployment

---

## 🛠 Tech Stack

- FastAPI
- spaCy
- PostgreSQL
- Docker
- Uvicorn

---

## 📦 Installation (Without Docker)

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/personality-analyzer-api.git
cd personality-analyzer-api
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run the Server

```bash
uvicorn app.main:app --reload
```

Server will start at:

**http://127.0.0.1:8000**

Swagger Docs available at:

**http://127.0.0.1:8000/docs**

---

## 🐳 Running with Docker

### Build & Run

```bash
docker-compose up --build
```

---

## 📤 API Usage

### Endpoint

`POST /api/v1/analyze`

### Request

Upload a PDF file.

### Response

```json
{
  "openness": 78,
  "conscientiousness": 85,
  "extraversion": 60,
  "agreeableness": 72,
  "neuroticism": 30,
  "recommended_role": "Project Manager"
}
```

---

## 📁 Project Structure

```
personality-analyzer-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── personality_engine/
│   │   ├── feature_extractor.py
│   │   ├── pipeline.py
│   │   ├── scoring.py
│   │   └── text_cleaner.py
│   ├── routes/
│   │   ├── analysis_routes.py
│   │   └── user_routes.py
│   └── utils/
│       └── pdf_parser.py
│
├── uploads/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 📌 Environment Variables

Create a `.env` file based on:

```env
DATABASE_URL=postgresql://user:password@db:5432/personality
DATABASE_URL_SYNC=postgresql://user:password@db:5432/personality
REDIS_URL=redis://redis:6379/0
SECRET_KEY=your_secret_key
DEBUG=true
```

---

## 📜 License

MIT License

---

## 👩‍💻 Author

Kajal Kumari

