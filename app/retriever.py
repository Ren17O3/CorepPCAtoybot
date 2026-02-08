from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from data.own_funds import OWN_FUNDS_RULES


class RuleRetriever:
    def __init__(self):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.chunks = OWN_FUNDS_RULES
        self.index = self.build_index(self.chunks)

    def build_index(self, chunks):
        embeddings = self.model.encode(chunks)
        dim = embeddings.shape[1]

        index = faiss.IndexFlatL2(dim)
        index.add(np.array(embeddings))
        return index

    def retrieve(self, query, k=3):
        query_embedding = self.model.encode([query])
        distances, indices = self.index.search(
            np.array(query_embedding), k
        )

        return [self.chunks[i] for i in indices[0]]
