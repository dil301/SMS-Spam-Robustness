"""Rebuild the prototype model outside Colab.

    python train_prototype_model.py
    python train_prototype_model.py --data-dir path/to/data
"""
import argparse
import os
import re

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

from sms_utils import EMAIL_RE, PHONE_RE, URL_RE, MODEL_DIR, SKLEARN_MODEL, normalise

SEED = 42
C = 100
THRESHOLD = 0.45
HERE = os.path.dirname(os.path.abspath(__file__))
# the datasets are searched for in the MSc Final layout first, then in the original project layout
DATA_CANDIDATES = [os.path.join(HERE, '..', '..', 'Data analysis', 'Datasets'),
                   os.path.join(HERE, '..', '..', 'papers and dataset')]
DEFAULT_DATA = next((d for d in DATA_CANDIDATES if os.path.isdir(d)), DATA_CANDIDATES[0])
SUPPLEMENT = os.path.join(HERE, '..', 'data', 'supplementary_messages.csv')

# benchmark normalisation, used only for de-duplication so the split matches the notebook
BENCH_MONEY_RE = re.compile(r'([£$€]\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:pounds|gbp|usd|dollars|p\b))', re.I)


def benchmark_key(text):
    text = EMAIL_RE.sub(' emailtoken ', text)
    text = URL_RE.sub(' urltoken ', text)
    text = BENCH_MONEY_RE.sub(' moneytoken ', text)
    text = PHONE_RE.sub(' phonetoken ', text)
    return re.sub(r'[^a-z]', '', text.lower())


def hybrid_pipeline():
    return Pipeline([
        ('tfidf', FeatureUnion([
            ('char', TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), sublinear_tf=True)),
            ('word', TfidfVectorizer(analyzer='word', ngram_range=(1, 2), sublinear_tf=True, token_pattern=r'(?u)\b\w+\b'))])),
        ('clf', LogisticRegression(C=C, class_weight='balanced', max_iter=3000, solver='liblinear'))])


def find(folder, name):
    for root, _, files in os.walk(folder):
        if name in files:
            return os.path.join(root, name)
    raise FileNotFoundError(f'{name} not found under {folder}')


def load_data(folder):
    rows = []
    with open(find(folder, 'SMSSpamCollection'), encoding='utf-8', errors='ignore') as f:
        for line in f:
            if '\t' in line:
                lab, txt = line.rstrip('\n').split('\t', 1)
                rows.append((lab.strip().lower(), txt))
    ssc = pd.DataFrame(rows, columns=['orig_label', 'text'])
    phd = pd.read_csv(find(folder, 'Dataset_5971.csv'), encoding='utf-8', encoding_errors='ignore')
    phd = phd.rename(columns={'LABEL': 'orig_label', 'TEXT': 'text'})[['orig_label', 'text']]
    phd['orig_label'] = phd['orig_label'].str.strip().str.lower()
    raw = pd.concat([ssc, phd], ignore_index=True)
    raw['text'] = raw['text'].astype(str)
    raw['label'] = (raw['orig_label'] != 'ham').astype(int)
    raw['key'] = raw['text'].map(benchmark_key)
    raw = raw[raw['key'].str.len() > 0]
    conflicts = raw.groupby('key')['label'].nunique()
    conflicts = set(conflicts[conflicts > 1].index)
    return raw[~raw['key'].isin(conflicts)].drop_duplicates('key').reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', default=DEFAULT_DATA)
    ap.add_argument('--supplement', default=SUPPLEMENT)
    args = ap.parse_args()

    data = load_data(args.data_dir)
    train, temp = train_test_split(data, test_size=0.30, stratify=data['label'], random_state=SEED)
    val, _ = train_test_split(temp, test_size=0.50, stratify=temp['label'], random_state=SEED)
    supp = pd.read_csv(args.supplement)
    supp = supp[supp['split'] == 'train']

    x_train = [normalise(t) for t in pd.concat([train['text'], supp['text']])]
    y_train = np.concatenate([train['label'].values, supp['label'].values])
    pipe = hybrid_pipeline().fit(x_train, y_train)
    calibrated = CalibratedClassifierCV(hybrid_pipeline(), cv=5, method='sigmoid').fit(x_train, y_train)

    p_val = calibrated.predict_proba([normalise(t) for t in val['text']])[:, 1]
    val_f1 = f1_score(val['label'], (p_val >= THRESHOLD).astype(int), average='macro')

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump({'name': 'Char + Word TF-IDF + LR', 'pipeline': pipe, 'calibrated': calibrated,
                 'threshold': THRESHOLD, 'normalisation': 'v2'}, SKLEARN_MODEL)
    print(f'{len(x_train)} training messages, validation macro-F1 {val_f1:.4f} at threshold {THRESHOLD}')
    print('Saved to', SKLEARN_MODEL)


if __name__ == '__main__':
    main()
