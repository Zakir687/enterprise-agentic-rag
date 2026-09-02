"""
CrossEncoder Reranker
AI CV Analyzer

Reranks retrieved CV chunks according to their relevance
to the user's question.
"""

from sentence_transformers import CrossEncoder
import numpy as np


class Reranker:

    # ========================================================
    # INITIALIZE
    # ========================================================

    def __init__(self):

        print(
            "Loading reranker model..."
        )

        self.model = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2"
        )

        print(
            "Reranker loaded successfully!"
        )


    # ========================================================
    # RERANK
    # ========================================================

    def rerank(
        self,
        question,
        results,
        top_k=4
    ):

        """
        Rerank retrieved Qdrant results.

        Returns the original Qdrant result objects,
        sorted by CrossEncoder relevance.
        """

        # ----------------------------------------------------
        # Validate question
        # ----------------------------------------------------

        if question is None:

            return []

        question = str(
            question
        ).strip()

        if not question:

            return []


        # ----------------------------------------------------
        # Validate results
        #
        # IMPORTANT:
        # Never use:
        #
        #     if not results
        #
        # because results may be a NumPy array.
        # ----------------------------------------------------

        if results is None:

            return []

        try:

            results = list(
                results
            )

        except TypeError:

            results = [
                results
            ]


        if len(results) == 0:

            return []


        # ====================================================
        # CREATE QUESTION-DOCUMENT PAIRS
        # ====================================================

        pairs = []

        valid_results = []


        for result in results:

            if result is None:

                continue

            payload = getattr(

                result,

                "payload",

                {}

            )

            if payload is None:

                payload = {}

            if not isinstance(
                payload,
                dict
            ):

                try:

                    payload = dict(
                        payload
                    )

                except Exception:

                    payload = {}


            text = payload.get(
                "text",
                ""
            )


            if text is None:

                continue


            if not isinstance(
                text,
                str
            ):

                text = str(
                    text
                )


            text = text.strip()


            if not text:

                continue


            pairs.append(

                [

                    question,

                    text

                ]

            )


            valid_results.append(
                result
            )


        # ----------------------------------------------------
        # Nothing usable
        # ----------------------------------------------------

        if len(pairs) == 0:

            return []


        # ====================================================
        # CROSSENCODER PREDICTION
        # ====================================================

        print(
            f"Reranking {len(pairs)} results..."
        )


        scores = self.model.predict(

            pairs

        )


        # ====================================================
        # NORMALIZE SCORES
        # ====================================================

        scores = np.asarray(
            scores
        ).reshape(-1)


        # ----------------------------------------------------
        # Safety check
        # ----------------------------------------------------

        if len(scores) != len(valid_results):

            raise ValueError(

                "Number of reranker scores "
                "does not match number of results."

            )


        # ====================================================
        # COMBINE RESULTS + SCORES
        # ====================================================

        ranked_results = list(

            zip(

                valid_results,

                scores

            )

        )


        # ====================================================
        # SORT
        # ====================================================

        ranked_results.sort(

            key=lambda item:
                float(item[1]),

            reverse=True

        )


        # ====================================================
        # TOP-K
        # ====================================================

        try:

            top_k = int(
                top_k
            )

        except Exception:

            top_k = 4


        if top_k <= 0:

            return []


        final_results = [

            result

            for result, score

            in ranked_results[
                :top_k
            ]

        ]


        print(

            f"Reranking complete. "
            f"Returning {len(final_results)} results."

        )


        return final_results


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()

    print(
        "=" * 60
    )

    print(
        "RERANKER TEST"
    )

    print(
        "=" * 60
    )


    # --------------------------------------------------------
    # Dummy result class for testing
    # --------------------------------------------------------

    class TestResult:

        def __init__(
            self,
            text
        ):

            self.payload = {

                "text": text

            }

            self.score = 0.0


    test_results = [

        TestResult(

            "The candidate has experience "
            "with Python, machine learning, "
            "Scikit-learn and data analysis."

        ),

        TestResult(

            "The candidate completed a "
            "Bachelor degree in Artificial Intelligence."

        ),

        TestResult(

            "The candidate developed a "
            "customer churn prediction project "
            "using Python and Scikit-learn."

        )

    ]


    question = (
        "What machine learning skills "
        "does the candidate have?"
    )


    reranker = None


    try:

        reranker = Reranker()


        results = reranker.rerank(

            question,

            test_results,

            top_k=2

        )


        print()

        print(
            "=" * 60
        )

        print(
            "RERANKED RESULTS"
        )

        print(
            "=" * 60
        )


        print(
            f"Results: {len(results)}"
        )


        for index, result in enumerate(

            results,

            start=1

        ):

            print()

            print(
                f"Result #{index}"
            )

            print(
                result.payload.get(
                    "text",
                    ""
                )
            )


        print()

        print(
            "=" * 60
        )

        print(
            "RERANKER TEST COMPLETE"
        )

        print(
            "=" * 60
        )


    except Exception as e:

        print()

        print(
            "=" * 60
        )

        print(
            "RERANKER TEST FAILED"
        )

        print(
            "=" * 60
        )

        print(
            f"{type(e).__name__}: {e}"
        )

        raise