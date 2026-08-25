from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    def __init__(self):

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )


    def create_embeddings(self, texts):

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings



if __name__ == "__main__":

    model = EmbeddingModel()


    sentences = [
        "Machine Learning research",
        "Applied Mathematics"
    ]


    vectors = model.create_embeddings(sentences)


    print("Number of vectors:", len(vectors))
    print("Vector size:", len(vectors[0]))

    print(vectors[0])