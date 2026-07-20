# 🛡️ SpamShield AI — Email Spam Classifier

> An AI-powered spam email detection system built with **Naive Bayes + TF-IDF** (scikit-learn) and a stunning glassmorphism frontend.

---

## 📁 Project Structure

```
SpamEmailClassifier/
├── backend/
│   ├── app.py              ← Flask API + ML model
│   ├── requirements.txt    ← Python dependencies
│   ├── install.bat         ← One-click setup script
│   ├── start_backend.bat   ← Start the API server
│   └── spam_model.pkl      ← Saved model (auto-generated)
│
└── frontend/
    ├── index.html          ← Main HTML page
    ├── style.css           ← Glassmorphism CSS styles
    └── app.js              ← Frontend logic & API calls
```

---

## 🚀 Quick Start (2 Steps)

### Step 1 — Setup & Start Backend

```bash
# Option A: Double-click these batch files in Explorer
backend/install.bat        # First time only (installs dependencies)
backend/start_backend.bat  # Starts Flask server on port 5000

# Option B: Manual (if you already have packages)
cd backend
pip install -r requirements.txt
python app.py
```

### Step 2 — Open Frontend

Simply open `frontend/index.html` in your browser (double-click it).

> ✅ That's it! The UI will connect to the backend automatically.

---

## 🤖 How the AI Works

```
Email Text
    ↓
Text Preprocessing   (lowercase → remove stopwords → lemmatize)
    ↓
TF-IDF Vectorizer    (5000 features, unigrams + bigrams)
    ↓
Multinomial Naive Bayes  (P(spam|text) vs P(ham|text))
    ↓
Prediction + Confidence Score
```

### Why Naive Bayes?
- ⚡ **Blazing fast** — classifies in milliseconds
- 📊 **Probabilistic** — gives confidence scores, not just yes/no
- 📝 **Text-native** — designed for word-frequency features
- 🏆 **Proven** — used in production spam filters since the 1990s

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/predict` | Classify email text |
| `GET`  | `/api/metrics` | Model performance metrics |
| `POST` | `/api/retrain` | Retrain model from scratch |
| `GET`  | `/api/examples` | Get sample emails |
| `GET`  | `/api/health` | Server health check |

### Example API Call

```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Congratulations! You won $1,000,000! Claim now!"}'
```

**Response:**
```json
{
  "prediction": "spam",
  "is_spam": true,
  "spam_prob": 94.7,
  "ham_prob": 5.3,
  "confidence": 94.7,
  "indicators": {
    "spam_keywords": ["congratulations", "win", "claim"],
    "has_suspicious_links": false,
    "has_monetary_numbers": true,
    "caps_word_count": 1
  }
}
```

---

## 🎨 Frontend Features

- **3 Tabs**: Classify | Analytics | How It Works
- **Real-time analysis** with animated confidence bars
- **Spam indicators**: keyword detection, link detection, monetary references, ALL CAPS
- **History panel**: remembers last 10 analyses (via localStorage)
- **Model metrics**: accuracy, precision, recall, F1 score
- **Retrain button**: rebuild model on demand
- **Dark glassmorphism UI** with animated background orbs

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| ML Model | Naive Bayes (scikit-learn) |
| Vectorizer | TF-IDF (scikit-learn) |
| Preprocessing | NLTK (stopwords, lemmatizer) |
| Backend | Python + Flask |
| Frontend | HTML + CSS + Vanilla JS |
| Styling | Glassmorphism + CSS animations |

---

## ⚙️ Requirements

- Python 3.8+
- Modern browser (Chrome, Firefox, Edge)
- No GPU needed — runs entirely on CPU
