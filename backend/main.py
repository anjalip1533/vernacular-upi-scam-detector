from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import re
import os

from database import (
    init_db, insert_scan_log, update_scan_log,
    fetch_recent_logs, fetch_stats
)

app = FastAPI(title="Vernacular UPI & Voice Scam Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

training_data = [
    ("Aapke khate mein Rs 15000 credit hone wale hain receive karne ke liye UPI PIN daalein", 1),
    ("Apna UPI PIN enter karein cashback claim karne ke liye turant", 1),
    ("Aapka bijli bill pending hai aaj raat light kat jayegi is link par click karke pay karein", 1),
    ("Sir main bank manager bol raha hoon aapka KYC expire ho gaya hai OTP aur PIN batayein", 1),
    ("OLX par aapka sofa kharidna hai maine QR code bheja hai scan karke paise le lein", 1),
    ("Lottery mein aapne 5 lakh jeete hain processing fee UPI par bhejein", 1),
    ("Aapka SIM card 24 ghante mein band ho jayega turant KYC update link par click karein", 1),
    ("Refund lene ke liye GPay ya PhonePe par request accept karein aur PIN daalein", 1),
    ("Sir delivery boy bol raha hoon parcel lene ke liye 5 rupaye UPI link se pay karein", 1),
    ("Income tax refund approved click here to enter bank details and UPI ID", 1),
    ("Congratulations you won a scratch card scan QR to receive Rs 2500 in bank", 1),
    ("Aapke account se galat transaction hua hai wapas paane ke liye ye code dial karein", 1),
    ("Tumcha bank account band honar aahe kyc update karnyasathi link var click kara", 1),
    ("Paise ghenyasathi tumcha UPI PIN taka", 1),
    ("Rs. 500.00 debited from A/c XX4321 on 11-12-26 via UPI Ref No 634512890123", 0),
    ("Rs. 1,250.00 credited to your A/c XX8910 via UPI from Rahul Sharma", 0),
    ("Your electricity bill of Rs 1420 for consumer no 987654 is generated. Pay via official app", 0),
    ("Dear customer your OTP for login is 482910. Do not share this OTP with anyone", 0),
    ("Kal subah 10 baje college mein presentation hai time par aa jana", 0),
    ("Bhai maine tujhe GPay par 300 rupaye bhej diye hain check kar lena", 0),
    ("Your Amazon order #402-1234567 has been shipped and will arrive tomorrow", 0),
    ("Meeting rescheduled to 4 PM today please join using the calendar link", 0),
    ("Thank you for shopping at DMart. Total paid Rs 845.50 via UPI", 0),
    ("Aapka mobile recharge Rs 299 successful ho gaya hai validity 28 days", 0),
    ("Mom ne bola hai ghar aate waqt doodh aur sabzi lete aana", 0),
    ("Your HDFC Bank statement for November 2026 has been sent to your registered email", 0),
]

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", " url_link ", text)
    text = re.sub(r"[^a-z0-9\s_]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

texts = [clean_text(t[0]) for t in training_data]
labels = [t[1] for t in training_data]

vectorizer = TfidfVectorizer(ngram_range=(1, 2))
X = vectorizer.fit_transform(texts)
model = LogisticRegression()
model.fit(X, labels)

SCAM_KEYWORDS = ["pin", "qr", "link", "kyc", "otp", "lottery", "refund", "expire", "block", "kat jayegi", "scan", "taka"]

def evaluate_message(message: str):
    cleaned = clean_text(message)
    vec = vectorizer.transform([cleaned])
    prob = float(model.predict_proba(vec)[0][1])

    matched = [kw for kw in SCAM_KEYWORDS if kw in cleaned.split()]
    if any(phrase in cleaned for phrase in ["upi pin", "pin daalein", "pin enter", "scan qr", "qr code", "pin taka"]):
        prob = max(prob, 0.94)
    elif len(matched) >= 2:
        prob = max(prob, 0.85)

    is_scam = prob >= 0.55
    confidence = round(prob * 100, 1)

    if confidence >= 75:
        risk_level = "HIGH RISK"
        advice = "Savdhaan! Yeh ek UPI/Phishing Scam hai. Paise receive karne ke liye kabhi UPI PIN na daalein aur unknown link/QR par click na karein."
    elif confidence >= 50:
        risk_level = "SUSPICIOUS"
        advice = "Saavdhan rahein! Is message mein sandigdh shabd hain. Official bank app se verify karein."
    else:
        risk_level = "SAFE"
        advice = "Yeh message surakshit (Legitimate) lag raha hai. Koi fraud pattern nahi mila."

    return is_scam, risk_level, confidence, matched, advice

class ScanRequest(BaseModel):
    message: str
    input_type: str = "SMS"

@app.post("/api/scan")
def scan_message(req: ScanRequest):
    is_scam, risk_level, confidence, matched, advice = evaluate_message(req.message)
    log_id = insert_scan_log(req.message, req.input_type, is_scam, risk_level, confidence, matched)
    return {
        "id": log_id,
        "is_scam": is_scam,
        "risk_level": risk_level,
        "confidence": confidence,
        "matched_keywords": matched,
        "advice": advice
    }

@app.put("/api/scan/{log_id}")
def edit_message(log_id: int, req: ScanRequest):
    is_scam, risk_level, confidence, matched, advice = evaluate_message(req.message)
    update_scan_log(log_id, req.message, req.input_type, is_scam, risk_level, confidence, matched)
    return {
        "id": log_id,
        "is_scam": is_scam,
        "risk_level": risk_level,
        "confidence": confidence,
        "matched_keywords": matched,
        "advice": advice
    }

@app.get("/api/history")
def get_history():
    return {
        "stats": fetch_stats(),
        "logs": fetch_recent_logs(25)
    }

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/")
def home():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))