from app.retrieval.embedding import EmbeddingModel
from app.retrieval.vector_store import VectorStore


class SearchEngine:

    # ========================================================
    # INITIALIZE
    # ========================================================

    def __init__(self):

        print("Initializing search engine...")

        self.embedding_model = EmbeddingModel()

        self.vector_store = VectorStore()


    # ========================================================
    # SEARCH ALL DOCUMENTS
    # ========================================================

    def search(
        self,
        query,
        limit=5
    ):

        print("\nCreating query embedding...")

        query_vector = (
            self.embedding_model.create_embeddings(
                [query]
            )[0]
        )


        print("Searching documents...")


        results = self.vector_store.search(

            query_vector,

            limit=limit

        )


        return self._clean_results(
            results
        )


    # ========================================================
    # SEARCH ONE CANDIDATE
    # ========================================================

    def search_candidate(
        self,
        query,
        candidate_id,
        limit=5
    ):

        """
        Search only inside one candidate's CV.
        """

        print(
            f"\nSearching candidate: {candidate_id}"
        )


        print(
            "Creating query embedding..."
        )


        query_vector = (
            self.embedding_model.create_embeddings(
                [query]
            )[0]
        )


        print(
            "Searching candidate documents..."
        )


        results = (
            self.vector_store.search_candidate(

                query_vector,

                candidate_id,

                limit=limit

            )
        )


        return self._clean_results(
            results
        )


    # ========================================================
    # CLEAN RESULTS
    # ========================================================

    def _clean_results(
        self,
        results
    ):

        filtered_results = []


        for result in results:

            payload = (
                result.payload or {}
            )


            text = payload.get(
                "text",
                ""
            )


            # ------------------------------------------------
            # Ignore empty chunks
            # ------------------------------------------------

            if not text.strip():

                continue


            # ------------------------------------------------
            # Remove obvious contact/header chunks
            #
            # IMPORTANT:
            # This is no longer based on Zakir specifically.
            # ------------------------------------------------

            lower_text = text.lower()


            # Only skip chunks that are basically
            # contact/header information.

            contact_indicators = [

                "github.com",

                "linkedin.com",

                "mailto:",

                "tel:",

            ]


            contact_count = sum(

                indicator in lower_text

                for indicator
                in contact_indicators

            )


            # Don't automatically remove every chunk
            # containing a phone/email because an
            # experience section could mention one.
            #
            # Skip only if several contact indicators
            # appear together.

            if contact_count >= 2:

                continue


            filtered_results.append(
                result
            )


        # ----------------------------------------------------
        # Sort by relevance
        # ----------------------------------------------------

        filtered_results = sorted(

            filtered_results,

            key=lambda x:
                x.score,

            reverse=True

        )


        return filtered_results


    # ========================================================
    # GET AVAILABLE CANDIDATES
    # ========================================================

    def get_candidates(self):

        """
        Return all candidates currently indexed.
        """

        return (
            self.vector_store.get_candidates()
        )


    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):

        try:

            self.vector_store.close()

        except Exception:

            pass


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    search_engine = SearchEngine()


    try:

        # ----------------------------------------------------
        # SHOW CANDIDATES
        # ----------------------------------------------------

        print(
            "\n===================="
        )

        print(
            "AVAILABLE CANDIDATES"
        )

        print(
            "===================="
        )


        candidates = (
            search_engine.get_candidates()
        )


        if candidates:

            for candidate_id, candidate_name in (
                candidates.items()
            ):

                print(
                    f"\nCandidate: {candidate_name}"
                )

                print(
                    f"ID: {candidate_id}"
                )

        else:

            print(
                "No candidates found."
            )


        # ----------------------------------------------------
        # TEST ALL-DOCUMENT SEARCH
        # ----------------------------------------------------

        query = (
            "What machine learning "
            "experience and technical "
            "skills does the candidate have?"
        )


        results = search_engine.search(

            query,

            limit=10

        )


        print(
            "\n===================="
        )

        print(
            "SEARCH RESULTS"
        )

        print(
            "===================="
        )


        for result in results:

            payload = (
                result.payload or {}
            )


            print(
                "\n----------------"
            )


            print(
                "Candidate:",
                payload.get(
                    "candidate_name",
                    "Unknown"
                )
            )


            print(
                "Candidate ID:",
                payload.get(
                    "candidate_id",
                    "Unknown"
                )
            )


            print(
                "Document:",
                payload.get(
                    "document_name",
                    "Unknown"
                )
            )


            print(
                "Page:",
                payload.get(
                    "page_number",
                    "Unknown"
                )
            )


            print(
                "Score:",
                round(
                    result.score,
                    3
                )
            )


            print(
                "\nText:"
            )


            print(
                payload.get(
                    "text",
                    ""
                )
            )


    finally:

        search_engine.close()