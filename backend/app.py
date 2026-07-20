"""
SpamShield AI — Backend API
Uses scikit-learn if available, falls back to built-in Pure Python Naive Bayes.
Requires: flask, flask-cors (already installed)
Optional: scikit-learn, scipy, nltk (for better accuracy)
"""

import os
import re
import math
import random
import json
from collections import defaultdict
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ─── Try to import scikit-learn (optional) ─────────────────────────────────────
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    from sklearn.pipeline import Pipeline
    import joblib
    SKLEARN_AVAILABLE = True
    print("[OK] scikit-learn detected -- using TF-IDF + MultinomialNB pipeline")
except ImportError:
    SKLEARN_AVAILABLE = False
    print("[WARN] scikit-learn not found -- using Pure Python Naive Bayes (still works great!)")

# ─── Try NLTK (optional) ──────────────────────────────────────────────────────
try:
    import nltk
    _nltk_dir = os.path.join(os.path.dirname(__file__), "nltk_data")
    os.makedirs(_nltk_dir, exist_ok=True)
    nltk.data.path.insert(0, _nltk_dir)
    for pkg, kind in [("stopwords","corpora"),("wordnet","corpora")]:
        try:
            nltk.data.find(f"{kind}/{pkg}")
        except LookupError:
            nltk.download(pkg, download_dir=_nltk_dir, quiet=True)
    from nltk.corpus import stopwords as _sw
    from nltk.stem import WordNetLemmatizer as _WNL
    STOP_WORDS  = set(_sw.words("english"))
    _lem        = _WNL()
    def lemmatize(w): return _lem.lemmatize(w)
    print("[OK] NLTK loaded")
except Exception:
    STOP_WORDS = {
        "a","an","the","and","or","but","in","on","at","to","for","of","with",
        "by","from","is","was","are","were","be","been","have","has","had",
        "do","does","did","will","would","could","should","i","me","my","we",
        "our","you","your","he","him","his","she","her","it","its","they",
        "them","their","this","that","these","those","not","no","so","just",
        "up","down","out","if","about","who","get","which","go","their"
    }
    def lemmatize(w): return w

# ─── Text Preprocessor ─────────────────────────────────────────────────────────
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", " url ", text)
    text = re.sub(r"\d+", " num ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = [lemmatize(t) for t in text.split() if t not in STOP_WORDS and len(t) > 1]
    return " ".join(tokens)

# ─── Training Data ─────────────────────────────────────────────────────────────
SPAM_SAMPLES = [
    "Congratulations! You have won a $1,000,000 prize. Click here to claim now!",
    "FREE entry in 2 weekly competitions to win FA Cup or Champions League",
    "You have been selected for a cash reward. Call now to claim your prize!",
    "WINNER!! As a valued network customer you have been selected to receive a prize",
    "Urgent! Your account has been compromised. Click link to verify immediately.",
    "Get rich quick! Make $5000 per week working from home. No experience needed!",
    "Hot singles in your area want to meet you tonight! Click here FREE",
    "You're pre-approved for a loan up to $50,000. Apply now, no credit check!",
    "Lose 30 pounds in 30 days with our miracle weight loss pill! Order now!",
    "Your PayPal account has been limited. Verify your information immediately.",
    "Claim your free iPhone 15 now! Limited offer expires tonight!",
    "Make money online guaranteed! Earn $500 daily from home easily!",
    "You have an unclaimed package. Confirm your address to receive it.",
    "Alert: Suspicious login detected. Click here to secure your account now!",
    "Exclusive deal: 90% off luxury watches. Today only! Buy now!",
    "Dear winner, you've been selected to receive a $500 gift card. Click to claim!",
    "Investment opportunity! Double your money in 7 days. Limited spots available.",
    "FREE casino bonus! Get $100 free chip. No deposit required!",
    "Cheap medications online! No prescription needed. Order now!",
    "You are the lucky winner of our monthly draw. Claim $10,000 now!",
    "URGENT: IRS notice. You owe back taxes. Call immediately to avoid arrest.",
    "Millions await you! You have inherited funds from a distant relative.",
    "Act now! Your computer has a virus. Call our toll-free support number.",
    "Buy discount software! Microsoft Office only $9.99. Instant download!",
    "Hot stock tip! XYZ Corp about to explode. Buy now before it is too late!",
    "Your credit score can be fixed in 24 hours. Call us now for free consultation.",
    "CONGRATULATIONS! You have been selected as our weekly lucky winner!",
    "Nigerian prince needs your help. Huge reward waiting for you!",
    "Special promo: Get 3 months free internet service. Sign up today!",
    "Work from home. Earn thousands per month. No skills required.",
    "You have a pending bank transfer of $3.5 million awaiting your claim.",
    "Debt relief program: eliminate all your debt legally and quickly!",
    "Free gift card offer! Complete survey to receive your $250 Amazon card.",
    "Dating site: Meet rich singles near you. Sign up for free!",
    "Win a luxury cruise vacation! You are our selected grand prize winner!",
    "Refinance your mortgage at 0% interest! Call us today!",
    "Exclusive members-only deal. Access premium content absolutely free!",
    "Urgent: Final notice before legal action. Pay overdue balance now.",
    "Make millions from home. Our proven system guarantees success!",
    "Your Apple ID has been locked. Verify your information to unlock it.",
    "Special discount only for you! Shop now and save 80% on everything!",
    "FREE RINGTONES! Send YES to receive your free ringtones today!",
    "You qualify for government relief funds. Claim $1200 now!",
    "FINAL WARNING: Your account will be deleted. Click here to keep it active.",
    "Cash loan approved! Get up to $10,000 deposited today. Bad credit ok!",
    "Your lottery ticket has won! Collect your prize before it expires!",
    "Winner selected! Claim your brand new car now before offer expires!",
    "Limited time offer! Buy one get one free on all products today only!",
    "You have been pre-selected for our exclusive rewards program. Join free!",
    "Earn passive income from home. Our system makes money for you 24/7!",
]

HAM_SAMPLES = [
    "Hey, are we still on for lunch tomorrow? Let me know what time works.",
    "Please find attached the quarterly report for your review.",
    "Just wanted to check in on the project status. Any updates from the team?",
    "Mom called while you were out. She wants you to call her back.",
    "The meeting has been rescheduled to Thursday at 3 PM in conference room B.",
    "I sent you the files you requested. Let me know if you need anything else.",
    "Happy birthday! Hope you have an amazing day with family and friends.",
    "The grocery list: milk, eggs, bread, butter, and coffee. Do not forget!",
    "Can you review my pull request when you get a chance? No rush.",
    "Looking forward to seeing you at the conference next week!",
    "The train is delayed by 20 minutes. I will be there a bit late, sorry!",
    "Please remember to bring your ID card for the office visit tomorrow.",
    "Your package has been shipped and will arrive by Friday afternoon.",
    "Thanks for your help with the presentation. It went really well!",
    "The book club meeting is at Sarah's house on Sunday at 6 PM.",
    "I will be working from home today. You can reach me on Slack or email.",
    "Can you please send me the invoice for last month's services?",
    "The kids school play is on Friday evening. Please try to make it!",
    "We are having a small gathering this weekend if you would like to join.",
    "Your appointment with Dr. Smith is confirmed for Monday at 10 AM.",
    "The report is ready for your review. I have attached the PDF version.",
    "Let us catch up over coffee this week if you are free.",
    "I am running 10 minutes late but I am on my way. See you soon!",
    "The deadline for the project submission is next Friday, not Thursday.",
    "Thank you for your excellent work on the client presentation yesterday.",
    "Can we reschedule our meeting to Wednesday? I have a conflict on Tuesday.",
    "Just finished reading that book you recommended. It was incredible!",
    "Your flight confirmation: Flight AA123 on July 25th at 8:30 AM.",
    "Reminder: Team standup meeting in 15 minutes. Join the Zoom link.",
    "The office will be closed on Monday for the public holiday.",
    "I have reviewed your proposal and have some feedback. Can we discuss?",
    "Your order has been delivered to your front door. Enjoy!",
    "Happy to inform you that your application has moved to the next round.",
    "Please submit your timesheet by end of business today. Thanks!",
    "The new feature has been deployed to production and is working fine.",
    "I have booked a table for 6 at the Italian restaurant on Saturday.",
    "Your subscription renewal invoice is attached for your reference.",
    "Great job on the presentation! The client was very impressed.",
    "We need to discuss the budget allocation for Q3. When are you free?",
    "The library books are due back next Tuesday. I will drop them off.",
    "Just checking if you received my email from last week about the contract.",
    "Congratulations on your promotion! Well deserved after all your hard work.",
    "The weekly newsletter: industry updates, team news, and upcoming events.",
    "Your medical test results are ready. Please log in to the patient portal.",
    "I will pick up the kids from school since you have a late meeting.",
    "Please review the attached contract and let me know if you have questions.",
    "The conference call with the client is set for tomorrow at 2 PM.",
    "Thanks for the introduction! I will reach out to John this week.",
    "The software update is scheduled for tonight. Expect brief downtime.",
    "Looking forward to our collaboration on this project. Welcome to the team!",
]

# ══════════════════════════════════════════════════════════════════════════════
# ENGINE A — scikit-learn Pipeline (when scipy/sklearn available)
# ══════════════════════════════════════════════════════════════════════════════
def build_sklearn_model():
    texts  = SPAM_SAMPLES + HAM_SAMPLES
    labels = ["spam"] * len(SPAM_SAMPLES) + ["ham"] * len(HAM_SAMPLES)
    aug_t, aug_l = [], []
    for t, l in zip(texts, labels):
        ws = t.split()
        if len(ws) > 5:
            aug_t += [" ".join(ws[1:]), " ".join(ws[:-1])]
            aug_l += [l, l]
    texts = texts + aug_t; labels = labels + aug_l
    comb = list(zip(texts, labels)); random.seed(42); random.shuffle(comb)
    texts, labels = zip(*comb)
    cleaned = [clean_text(t) for t in texts]
    X_tr, X_te, y_tr, y_te = train_test_split(cleaned, labels, test_size=0.2, random_state=42, stratify=labels)
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1,2), min_df=1, sublinear_tf=True)),
        ("clf",   MultinomialNB(alpha=0.1))
    ])
    pipe.fit(X_tr, y_tr)
    yp = pipe.predict(X_te)
    m = {
        "accuracy":   round(accuracy_score(y_te, yp) * 100, 2),
        "precision":  round(precision_score(y_te, yp, pos_label="spam") * 100, 2),
        "recall":     round(recall_score(y_te, yp, pos_label="spam") * 100, 2),
        "f1_score":   round(f1_score(y_te, yp, pos_label="spam") * 100, 2),
        "train_size": len(X_tr), "test_size": len(X_te),
        "engine": "scikit-learn (TF-IDF + MultinomialNB)"
    }
    return pipe, m

# ══════════════════════════════════════════════════════════════════════════════
# ENGINE B — Pure Python Naive Bayes (no external ML needed)
# ══════════════════════════════════════════════════════════════════════════════
class PurePythonNB:
    def __init__(self, alpha=0.1):
        self.alpha = alpha
        self.priors = {}; self.word_counts = {}; self.totals = {}; self.vocab = set()

    def _features(self, text):
        toks = clean_text(text).split()
        bigs = [toks[i] + " " + toks[i+1] for i in range(len(toks)-1)]
        return toks + bigs

    def fit(self, texts, labels):
        classes = list(set(labels))
        n = len(labels)
        cnt = defaultdict(int)
        for l in labels: cnt[l] += 1
        self.priors = {c: cnt[c]/n for c in classes}
        self.word_counts = {c: defaultdict(int) for c in classes}
        self.totals = {c: 0 for c in classes}
        for t, l in zip(texts, labels):
            for f in self._features(t):
                self.word_counts[l][f] += 1
                self.totals[l] += 1
                self.vocab.add(f)
        self.vocab_size = len(self.vocab)
        self.classes_ = classes

    def predict_proba_single(self, text):
        feats = self._features(text)
        lps = {}
        for c in self.classes_:
            lp = math.log(self.priors[c])
            denom = self.totals[c] + self.alpha * self.vocab_size
            for f in feats:
                lp += math.log((self.word_counts[c].get(f, 0) + self.alpha) / denom)
            lps[c] = lp
        mx = max(lps.values())
        exps = {c: math.exp(v - mx) for c, v in lps.items()}
        tot = sum(exps.values())
        return {c: exps[c]/tot for c in self.classes_}

    def predict(self, text):
        return max(self.predict_proba_single(text), key=self.predict_proba_single(text).get)

def build_pure_model():
    texts  = SPAM_SAMPLES + HAM_SAMPLES
    labels = ["spam"] * len(SPAM_SAMPLES) + ["ham"] * len(HAM_SAMPLES)
    aug_t, aug_l = [], []
    for t, l in zip(texts, labels):
        ws = t.split()
        if len(ws) > 5:
            aug_t += [" ".join(ws[1:]), " ".join(ws[:-1])]
            aug_l += [l, l]
    texts = texts + aug_t; labels = labels + aug_l
    comb = list(zip(texts, labels)); random.seed(42); random.shuffle(comb)
    texts, labels = zip(*comb)
    split = int(0.8 * len(texts))
    X_tr, X_te = texts[:split], texts[split:]
    y_tr, y_te = labels[:split], labels[split:]
    clf = PurePythonNB(alpha=0.1)
    clf.fit(X_tr, y_tr)
    y_pred = [clf.predict(t) for t in X_te]
    tp = sum(1 for p,y in zip(y_pred,y_te) if p=="spam" and y=="spam")
    fp = sum(1 for p,y in zip(y_pred,y_te) if p=="spam" and y=="ham")
    fn = sum(1 for p,y in zip(y_pred,y_te) if p=="ham"  and y=="spam")
    tn = sum(1 for p,y in zip(y_pred,y_te) if p=="ham"  and y=="ham")
    acc  = round((tp+tn)/len(y_te)*100, 2)
    prec = round((tp/(tp+fp) if tp+fp>0 else 0)*100, 2)
    rec  = round((tp/(tp+fn) if tp+fn>0 else 0)*100, 2)
    f1   = round((2*prec*rec/(prec+rec) if prec+rec>0 else 0), 2)
    m = {
        "accuracy": acc, "precision": prec, "recall": rec, "f1_score": f1,
        "train_size": len(X_tr), "test_size": len(X_te),
        "engine": "Pure Python Naive Bayes"
    }
    return clf, m

# ─── Initialize model ──────────────────────────────────────────────────────────
print("[*] Training SpamShield AI model...")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "spam_model.pkl")

if SKLEARN_AVAILABLE:
    try:
        if os.path.exists(MODEL_PATH):
            data = joblib.load(MODEL_PATH)
            model, model_metrics = data["model"], data["metrics"]
            print(f"[OK] Sklearn model loaded from cache. Accuracy: {model_metrics['accuracy']}%")
            USE_SKLEARN = True
        else:
            model, model_metrics = build_sklearn_model()
            joblib.dump({"model": model, "metrics": model_metrics}, MODEL_PATH)
            print(f"[OK] Sklearn model trained. Accuracy: {model_metrics['accuracy']}%")
            USE_SKLEARN = True
    except Exception as e:
        print(f"[WARN] sklearn error ({e}), falling back to pure Python")
        model, model_metrics = build_pure_model()
        USE_SKLEARN = False
else:
    model, model_metrics = build_pure_model()
    USE_SKLEARN = False
    print(f"[OK] Pure Python model trained. Accuracy: {model_metrics['accuracy']}%")

print(f"[READY] SpamShield AI ready! Engine: {model_metrics['engine']}")

# ─── Predict helper ────────────────────────────────────────────────────────────
def run_predict(text):
    if USE_SKLEARN:
        cleaned = clean_text(text)
        pred    = model.predict([cleaned])[0]
        proba   = model.predict_proba([cleaned])[0]
        classes = list(model.classes_)
        sp = round(float(proba[classes.index("spam")]) * 100, 2)
        hp = round(float(proba[classes.index("ham")])  * 100, 2)
    else:
        proba = model.predict_proba_single(text)
        pred  = model.predict(text)
        sp = round(proba.get("spam", 0) * 100, 2)
        hp = round(proba.get("ham",  0) * 100, 2)
    return pred, sp, hp

# ─── Routes ────────────────────────────────────────────────────────────────────
SPAM_KEYWORDS = [
    "free","win","winner","prize","claim","click","urgent","offer",
    "limited","selected","congratulations","guaranteed","money","cash",
    "credit","loan","discount","buy","cheap","deal","exclusive","alert",
    "verify","suspended","expire","reward"
]

@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "Missing 'text' field"}), 400
    text = data["text"].strip()
    if not text:
        return jsonify({"error": "Email text cannot be empty"}), 400

    pred, spam_prob, ham_prob = run_predict(text)
    tl = text.lower()
    found_kws  = [kw for kw in SPAM_KEYWORDS if re.search(r'\b'+re.escape(kw)+r'\b', tl)]
    has_links  = bool(re.search(r"http|www|\.com|\.net|\.org|bit\.ly", tl))
    has_money  = bool(re.search(r"\$[\d,]+|\d+%|\d{5,}", text))
    caps_count = sum(1 for w in text.split() if w.isupper() and len(w) > 2)

    return jsonify({
        "prediction": pred, "is_spam": pred == "spam",
        "spam_prob": spam_prob, "ham_prob": ham_prob,
        "confidence": spam_prob if pred == "spam" else ham_prob,
        "indicators": {
            "spam_keywords":        found_kws[:8],
            "has_suspicious_links": has_links,
            "has_monetary_numbers": has_money,
            "caps_word_count":      caps_count,
        }
    })

@app.route("/api/metrics", methods=["GET"])
def metrics():
    return jsonify(model_metrics)

@app.route("/api/retrain", methods=["POST"])
def retrain():
    global model, model_metrics, USE_SKLEARN
    if os.path.exists(MODEL_PATH):
        os.remove(MODEL_PATH)
    if SKLEARN_AVAILABLE:
        try:
            model, model_metrics = build_sklearn_model()
            joblib.dump({"model": model, "metrics": model_metrics}, MODEL_PATH)
            USE_SKLEARN = True
        except Exception:
            model, model_metrics = build_pure_model()
            USE_SKLEARN = False
    else:
        model, model_metrics = build_pure_model()
    return jsonify({"message": "Retrained successfully!", "metrics": model_metrics})

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "engine": model_metrics.get("engine"), "model_loaded": True})

@app.route("/api/examples", methods=["GET"])
def examples():
    return jsonify({
        "spam_examples": [
            "Congratulations! You've won a $1,000,000 prize! Click here to claim NOW! Limited time offer expires tonight!",
            "URGENT: Your PayPal account has been compromised. Verify your information immediately or lose access forever!",
            "FREE iPhone 15 for selected customers only! Limited time offer. Click now to claim your free gift!",
        ],
        "ham_examples": [
            "Hey, can we reschedule our meeting to Thursday at 3 PM? I have a conflict on Tuesday afternoon.",
            "Please find the quarterly sales report attached. Looking forward to your feedback on the Q3 numbers.",
            "Your order has been shipped and will arrive by Friday. Please let me know if you have any questions.",
        ]
    })

if __name__ == "__main__":
    print("[START] Starting SpamShield AI API --> http://localhost:5000")
    app.run(debug=False, port=5000, host="0.0.0.0")
