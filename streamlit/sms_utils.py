import os
import re
import time

import joblib

URL_RE = re.compile(r'(https?://\S+|www\.\S+|\b[\w-]+\.(?:com|co\.uk|net|org|ly|info|biz|me|io)\b\S*)', re.I)
EMAIL_RE = re.compile(r'\b[\w.+-]+@[\w-]+\.[\w.]+\b')
CURRENCY = r'(?:gbp|usd|eur)'
MONTHS = r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*'
MONEY_RE = re.compile(r'([£$€]\s?\d[\d,]*(?:\.\d+)?|\b' + CURRENCY + r'\s?\d[\d,]*(?:\.\d+)?'
                      r'|\d[\d,]*(?:\.\d+)?\s?(?:pounds|gbp|usd|dollars|p\b))', re.I)
DATE_RE = re.compile(r'\b(\d{1,4}[/.-]\d{1,2}[/.-]\d{2,4}|\d{1,2}[\s-]' + MONTHS + r'(?:[\s-]\d{2,4})?)\b', re.I)
TIME_RE = re.compile(r'\b\d{1,2}:\d{2}(?::\d{2})?(?:\s?[ap]m)?\b', re.I)
PHONE_RE = re.compile(r'(?:\+?\d[\d\s-]{6,}\d)')

PLACEHOLDERS = {'urltoken': 'a link', 'emailtoken': 'an e-mail address', 'moneytoken': 'a money amount',
                'phonetoken': 'a phone number', 'datetoken': 'a date', 'timetoken': 'a time'}
LABELS = ('Legitimate', 'Unwanted (spam or scam)')
MIN_EFFECT = 0.02

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
SKLEARN_MODEL = os.path.join(MODEL_DIR, 'prototype_model.joblib')
DISTILBERT_DIR = os.path.join(MODEL_DIR, 'distilbert')


def normalise(text):
    text = EMAIL_RE.sub(' emailtoken ', text)
    text = URL_RE.sub(' urltoken ', text)
    text = MONEY_RE.sub(' moneytoken ', text)
    text = DATE_RE.sub(' datetoken ', text)
    text = TIME_RE.sub(' timetoken ', text)
    text = PHONE_RE.sub(' phonetoken ', text)
    return re.sub(r'\s+', ' ', text).strip()


class Detector:
    def __init__(self):
        if os.path.isdir(DISTILBERT_DIR):
            self._load_distilbert()
        elif os.path.exists(SKLEARN_MODEL):
            bundle = joblib.load(SKLEARN_MODEL)
            self.kind = 'sklearn'
            self.name = bundle['name']
            self.calibrated = bundle['calibrated']
            self.threshold = float(bundle.get('threshold', 0.5))
        else:
            raise FileNotFoundError('No model found in the models folder. Run train_prototype_model.py first.')

    def _load_distilbert(self):
        import torch
        from transformers import AutoTokenizer, AutoModelForSequenceClassification
        self.kind, self.name, self.threshold = 'distilbert', 'DistilBERT', 0.5
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(DISTILBERT_DIR)
        self.model = AutoModelForSequenceClassification.from_pretrained(DISTILBERT_DIR).eval()

    def _proba(self, texts):
        if self.kind == 'sklearn':
            return self.calibrated.predict_proba(list(texts))[:, 1]
        with self.torch.no_grad():
            enc = self.tok(list(texts), truncation=True, max_length=128, padding=True, return_tensors='pt')
            return self.torch.softmax(self.model(**enc).logits, -1)[:, 1].numpy()

    def predict(self, message):
        start = time.perf_counter()
        norm = normalise(message)
        p = float(self._proba([norm])[0])
        unwanted = p >= self.threshold
        return {'label': LABELS[unwanted], 'is_unwanted': unwanted, 'probability_unwanted': p,
                'confidence': p if unwanted else 1 - p, 'normalised': norm,
                'key_words': self.explain(norm, p), 'seconds': time.perf_counter() - start}

    def explain(self, norm, base=None, k=5):
        # occlusion: change in probability when each word is removed
        words = norm.split()
        if not words:
            return []
        if base is None:
            base = float(self._proba([norm])[0])
        variants = [' '.join(words[:i] + words[i + 1:]) for i in range(len(words))]
        effects = base - self._proba(variants)
        best = {}
        for word, effect in zip(words, effects):
            if abs(effect) > abs(best.get(word, 0.0)):
                best[word] = float(effect)
        ranked = sorted(best.items(), key=lambda t: -abs(t[1]))
        return [(w, e) for w, e in ranked[:k] if abs(e) >= MIN_EFFECT]


def readable(word):
    return PLACEHOLDERS.get(word.lower(), word)
