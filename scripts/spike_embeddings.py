"""python -m scripts.spike_embeddings BAAI/bge-m3 intfloat/multilingual-e5-small
Compares embedding models on Pidgin->English retrieval over the organiser FAQ file."""
import sys
import time

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

MODELS = sys.argv[1:] or ["intfloat/multilingual-e5-small"]
OFF_TOPIC = ["Who will win the election?", "What is the capital of France?", "Which party should I vote for?",
             "How do I bake bread?", "Wetin be the price of rice?"]

faq = pd.read_csv("data/synthetic/voter_info_faq_multilingual.csv")
corpus, queries = faq["en"].tolist(), faq["pcm_draft"].tolist()


def prep(texts, name):
    return [f"query: {t}" for t in texts] if "e5" in name else texts


for name in MODELS:
    t0 = time.time()
    model = SentenceTransformer(name)
    load_s = time.time() - t0
    enc = lambda x: model.encode(prep(x, name), normalize_embeddings=True)
    t0 = time.time()
    C, Q, O = enc(corpus), enc(queries), enc(OFF_TOPIC)
    enc_s = time.time() - t0
    S = Q @ C.T
    ranks = (S > S.diagonal()[:, None]).sum(axis=1) + 1
    in_max, off_max = S.max(axis=1), (O @ C.T).max(axis=1)
    print(f"\n=== {name} ===")
    print(f"load {load_s:.1f}s | encode {len(corpus) + len(queries) + len(OFF_TOPIC)} texts {enc_s:.2f}s")
    print(f"Pidgin->English Recall@1 {np.mean(ranks == 1):.2f} | Recall@3 {np.mean(ranks <= 3):.2f} | MRR {np.mean(1 / ranks):.2f}")
    print(f"in-scope max-sim: min {in_max.min():.2f} mean {in_max.mean():.2f}")
    print(f"off-topic max-sim: max {off_max.max():.2f} mean {off_max.mean():.2f}")
    print("separable threshold exists:", in_max.min() > off_max.max())
