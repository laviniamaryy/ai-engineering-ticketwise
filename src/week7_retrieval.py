import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np


ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = ROOT / "config/week7_rag_config_v1.json"

CONFIG = json.loads(
    CONFIG_PATH.read_text(encoding="utf-8")
)

REVIEW_PATH = ROOT / CONFIG["source_review"]

REVIEW = json.loads(
    REVIEW_PATH.read_text(encoding="utf-8")
)

BASE_URL = CONFIG["ollama"]["base_url"]

EMBEDDING = CONFIG["embedding"]

RETRIEVAL = CONFIG["retrieval"]


def ollama_request(endpoint, payload=None):

    if BASE_URL != "http://127.0.0.1:11434":
        raise ValueError("Only local Ollama access is permitted.")

    data = None

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    request = Request(
        BASE_URL + endpoint,
        data=data,
        headers={"Content-Type": "application/json"}
    )

    with urlopen(request, timeout=180) as response:
        return json.loads(response.read().decode("utf-8"))


def verify_embedding_model():

    models = ollama_request("/api/tags")["models"]

    for model in models:

        if model.get("name") == EMBEDDING["model"]:

            digest = model.get("digest", "").removeprefix("sha256:")

            if not digest.startswith(EMBEDDING["model_id"]):
                raise ValueError("Embedding model version mismatch.")

            return

    raise ValueError("Required embedding model is unavailable.")


def embed_texts(texts):

    response = ollama_request(
        "/api/embed",
        {
            "model": EMBEDDING["model"],
            "input": texts,
            "truncate": False
        }
    )

    vectors = np.asarray(
        response["embeddings"],
        dtype=np.float32
    )

    expected_shape = (
        len(texts),
        EMBEDDING["dimensions"]
    )

    if vectors.shape != expected_shape:
        raise ValueError("Unexpected embedding dimensions.")

    if not np.isfinite(vectors).all():
        raise ValueError("Invalid embedding values.")

    norms = np.linalg.norm(
        vectors,
        axis=1,
        keepdims=True
    )

    if np.any(norms == 0):
        raise ValueError("Zero-length embedding detected.")

    return vectors / norms


def load_eligible_records():

    corpus_path = ROOT / REVIEW["corpus"]

    rows = [
        json.loads(line)
        for line in corpus_path.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]

    if len(rows) != REVIEW["total_records"]:
        raise ValueError("Corpus record count has changed.")

    record_ids = [row["record_id"] for row in rows]

    if len(set(record_ids)) != len(rows):
        raise ValueError("Duplicate record IDs detected.")

    if set(record_ids) != set(REVIEW["record_pages"]):
        raise ValueError("Source review record mismatch.")

    eligible = []

    excluded = set(REVIEW["excluded_record_ids"])

    for row in rows:

        source = REVIEW["sources"].get(row["source"])

        if source is None:
            raise ValueError("Unapproved source detected.")

        if row["source_sha256"] != source["sha256"]:
            raise ValueError("Source fingerprint mismatch.")

        if not isinstance(row["text"], str) or not row["text"].strip():
            raise ValueError("Invalid record text.")

        if row["record_id"] in excluded:
            continue

        eligible.append({
            "record_id": row["record_id"],
            "text": row["text"],
            "source": row["source"],
            "source_sha256": row["source_sha256"],
            "pages": REVIEW["record_pages"][row["record_id"]],
            "url": source["url"]
        })

    if len(eligible) != REVIEW["eligible_records"]:
        raise ValueError("Unexpected eligible record count.")

    return eligible


def index_signature():

    fingerprint = hashlib.sha256()

    fingerprint.update(
        (ROOT / REVIEW["corpus"]).read_bytes()
    )

    fingerprint.update(REVIEW_PATH.read_bytes())

    fingerprint.update(
        json.dumps(EMBEDDING, sort_keys=True).encode("utf-8")
    )

    return fingerprint.hexdigest()


class TicketWiseRetriever:

    def __init__(self):

        verify_embedding_model()

        self.records = load_eligible_records()

        self.index_path = ROOT / RETRIEVAL["index_path"]

        self.signature = index_signature()

        self.vectors = self.load_or_build_index()

    def load_or_build_index(self):

        ids = np.asarray([
            record["record_id"]
            for record in self.records
        ])

        if self.index_path.exists():

            with np.load(
                self.index_path,
                allow_pickle=False
            ) as cache:

                if (
                    str(cache["signature"].item()) == self.signature
                    and np.array_equal(cache["record_ids"], ids)
                    and cache["vectors"].shape == (
                        len(self.records),
                        EMBEDDING["dimensions"]
                    )
                    and np.isfinite(cache["vectors"]).all()
                ):

                    return cache["vectors"].copy()

        vectors = []
        batch_size = 8

        for start in range(0, len(self.records), batch_size):

            batch = self.records[start:start + batch_size]

            texts = [
                EMBEDDING["document_prefix"] + record["text"]
                for record in batch
            ]

            vectors.append(embed_texts(texts))

            print(
                f"Indexed {start + len(batch)}/{len(self.records)} records"
            )

        matrix = np.vstack(vectors)

        self.index_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        np.savez_compressed(
            self.index_path,
            vectors=matrix,
            record_ids=ids,
            signature=self.signature
        )

        return matrix

    def search(self, question, top_k=3, min_similarity=None):

        if not isinstance(question, str) or not question.strip():
            raise ValueError("A valid question is required.")

        if len(question) > 500:
            raise ValueError("Question exceeds the input limit.")

        if not isinstance(top_k, int) or not 1 <= top_k <= len(self.records):
            raise ValueError("Invalid top-k value.")

        query = EMBEDDING["query_prefix"] + question.strip()

        query_vector = embed_texts([query])[0]

        scores = self.vectors @ query_vector

        ranked = np.argsort(
            -scores,
            kind="stable"
        )[:top_k]

        results = []

        for index in ranked:

            score = float(scores[index])

            if min_similarity is not None and score < min_similarity:
                continue

            result = dict(self.records[index])

            result["similarity"] = score

            results.append(result)

        return results


if __name__ == "__main__":

    retriever = TicketWiseRetriever()

    print("\nRetrieval index ready.")
    print("Eligible records:", len(retriever.records))
    print("Index shape:", retriever.vectors.shape)

    question = "Where can I find my purchased e-ticket?"

    print("\nQuestion:", question)

    for item in retriever.search(question, top_k=3):

        print({
            "record_id": item["record_id"],
            "source": item["source"],
            "pages": item["pages"],
            "similarity": round(item["similarity"], 4)
        })