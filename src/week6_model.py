
import json
import ast
import sklearn

from pathlib import Path
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

ROOT = Path(__file__).resolve().parents[1]


# Reuse the original Week 5 training examples
def load_training_data():
    source = ROOT / "evaluation/week5_router.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "train":
                    return ast.literal_eval(node.value)

    raise ValueError("Week 5 training data not found.")


# Recreate the selected model using the same configuration
def load_model():
    train = load_training_data()

    X = sum(train.values(), [])
    y = [
        label
        for label in train
        for _ in train[label]
    ]

    model = make_pipeline(
        TfidfVectorizer(),
        MultinomialNB()
    )

    model.fit(X, y)

    return model


# Step 0: Smoke test
if __name__ == "__main__":

    eval_path = ROOT / "evaluation/week5_private_eval.json"

    with open(eval_path, encoding="utf-8") as f:
        test_set = json.load(f)

    assert len(test_set) == 10
    assert len({item["id"] for item in test_set}) == 10

    model = load_model()

    question = "Could you check the payment status of booking TW999?"
    prediction = model.predict([question])[0]

    print("Model: MultinomialNB")
    print("Scikit-learn version:", sklearn.__version__)
    print("Evaluation items loaded:", len(test_set))
    print("Question:", question)
    print("Predicted action:", prediction)

    assert prediction == "order"

    print("Smoke test: PASSED")
