<div align="center">
  <img src="frontend/logo.svg" alt="Vernacular UPI Scam Detector Logo" width="85" />
  <h1>Vernacular UPI & Voice Scam Detection System</h1>
  <p><b>Real-Time Lightweight NLP & Speech-to-Text Security Engine for Hinglish, Marathi & English Payment Frauds</b></p>
</div>

---

## 📌 Problem Statement
With the rapid adoption of UPI in India, cybercriminals have shifted from standard English phishing to **vernacular and code-mixed (Hinglish/Marathi)** social engineering attacks via SMS and fake customer-care calls (e.g., *"UPI PIN daalein cashback receive karne ke liye"*). Traditional rule-based English spam filters fail to detect local linguistic patterns in real time.

## 🚀 Key Features
- **Vernacular NLP Risk Engine:** Classifies Hinglish, Marathi, and English messages using TF-IDF (`ngram_range=(1,2)`) + Logistic Regression combined with social-engineering trigger heuristics.
- **Live Voice Call Detection:** Integrated Web Speech API (`en-IN`) captures live microphone audio, transcribes call speech in real time, and flags fraudulent KYC/PIN requests immediately.
- **Full-Stack Audit Logging (SQLite / PostgreSQL Ready):** Persists every scan with channel metadata (`SMS`, `VOICE_CALL`, `WHATSAPP`), risk score, matched triggers, and timestamp.
- **Interactive Dashboard:** Supports live message editing (database update), view-level filtering, and real-time threat metrics.

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **Machine Learning / NLP:** Scikit-Learn (`TfidfVectorizer`, `LogisticRegression`), Regex Preprocessing
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Web Speech API
- **Database:** SQLite3 (`schema.sql` compatible with PostgreSQL / AWS RDS)

## 📂 Project Architecture
```text
Vernacular_UPI_Scam_Detector_FullStack/
├── backend/
│   ├── main.py          # FastAPI REST API & NLP Inference Engine
│   └── database.py      # SQLite CRUD & Audit Log Queries
├── frontend/
│   ├── logo.svg         # Custom Vector Shield Logo
│   ├── index.html       # Real-Time Analyzer & Audit Dashboard
│   ├── style.css        # Responsive Dark Theme UI
│   └── app.js           # REST API Client & Live Mic Speech-to-Text
├── schema.sql           # Relational Database Schema
├── requirements.txt     # Python Dependencies
└── README.md            # Project Documentation