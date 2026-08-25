from sentence_transformers import CrossEncoder



class Reranker:


    def __init__(self):

        print("Loading reranker model...")

        self.model = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2"
        )

        print("Reranker loaded successfully!")



    def rerank(
        self,
        question,
        results,
        top_k=2
    ):


        if not results:

            return []



        pairs = []


        for result in results:


            text = result.payload.get(
                "text",
                ""
            )


            pairs.append(
                [
                    question,
                    text
                ]
            )



        scores = self.model.predict(
            pairs
        )



        ranked_results = sorted(

            zip(results, scores),

            key=lambda x: x[1],

            reverse=True

        )



        final_results = []


        for item in ranked_results[:top_k]:

            final_results.append(
                item[0]
            )



        return final_results