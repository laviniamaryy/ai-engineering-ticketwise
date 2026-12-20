"""Run with Python 3.12 and scikit-learn==1.8.0. Keep private files beside this script."""
import csv, json, time, statistics, sklearn
from pathlib import Path
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

base = Path(__file__).resolve().parent
train = {
    'policy': ['How do I buy tickets?', 'What are the payment methods?', 'What is the refund policy?', 'Where can I download tickets?', 'Explain the ticket limit', 'Can I show a digital ticket?', 'How long is checkout?', 'What are the general exchange rules?'],
    'order': ['Check my order TW101', 'Was my payment successful for TW102?', 'Look up my booking TW103', 'Find the status of TW104', 'Did my order go through TW105?', 'Is booking TW106 confirmed?', 'Track my purchase TW107', 'Check if TW108 is pending'],
    'refund': ['Can I get a refund for TW201?', 'Check refund eligibility for TW202', 'Is my cancelled show TW203 refundable?', 'Can I claim money back on TW204?', 'Does TW205 qualify for reimbursement?', 'Assess my refund request TW206', 'Can I return booking TW207 for a refund?', 'My show was postponed can I get my money back TW208?']}
X = sum(train.values(), [])
y = [label for label in train for _ in train[label]]
items = json.loads((base/'week5_private_eval.json').read_text())
assert len(items) == len({i['id'] for i in items}) == 10
assert len({i['question'] for i in items}) == 10
assert all(i['ground_truth'] in train and i['question'] not in X for i in items)
with (base/'week5_evaluation_results.csv').open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow('model version id expected predicted correct latency_ms error fit_ms status failure_type config usage'.split())
    for clf in [LogisticRegression(random_state=42), MultinomialNB(), LinearSVC(random_state=42)]:
        model = make_pipeline(TfidfVectorizer(), clf)
        name = type(clf).__name__
        start = time.perf_counter()
        model.fit(X, y)
        fit = round((time.perf_counter()-start)*1000, 5)
        times, hit, missed = [], 0, []
        for i in items:
            question = [i['question']]
            pred = error = ''
            start = time.perf_counter()
            try:
                pred = model.predict(question)[0]
            except Exception as exc:
                error = repr(exc)
            ms = round((time.perf_counter()-start)*1000, 5)
            if not error:
                times.append(ms)
            ok = int(pred == i['ground_truth'])
            hit += ok
            if not ok:
                missed.append((i['id'],pred))
            w.writerow([name, sklearn.__version__, i['id'], i['ground_truth'], pred, ok, ms, error, fit, 'ERROR' if error else 'OK', 'execution' if error else ('none' if ok else 'misroute'), 'v1 TF-IDF defaults', 'local CPU'])
        print(name, hit, len(times), statistics.median(times) if times else None, max(times,default=None), fit, missed)
