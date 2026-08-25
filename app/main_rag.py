from app.retrieval.embedding import EmbeddingModel
from app.retrieval.vector_store import VectorStore
from app.retrieval.reranker import Reranker
from app.generation.llm import OllamaLLM


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):

    """
    Clean retrieved document text.
    """

    if not text:
        return ""

    text = text.replace("\x00", "")
    text = text.replace("•", "-")

    lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        lines.append(line)

    return "\n".join(lines)


# ============================================================
# NORMALIZE QUESTION
# ============================================================

def normalize_question(question):

    """
    Basic normalization only.

    We do NOT hard-code question categories.
    """

    if not question:
        return ""

    question = question.strip()

    question = " ".join(
        question.split()
    )

    return question


# ============================================================
# RAG SYSTEM
# ============================================================

class RAGSystem:

    def __init__(self):

        print("\n==============================")
        print("Initializing RAG system")
        print("==============================")

        # ----------------------------------------------------
        # Embedding model
        # ----------------------------------------------------

        print("\nLoading embedding model...")

        self.embedding_model = EmbeddingModel()

        # ----------------------------------------------------
        # Vector store
        # ----------------------------------------------------

        print("\nLoading vector store...")

        self.vector_store = VectorStore()

        # ----------------------------------------------------
        # Reranker
        # ----------------------------------------------------

        print("\nLoading reranker...")

        self.reranker = Reranker()

        # ----------------------------------------------------
        # Ollama
        # ----------------------------------------------------

        print("\nLoading Ollama LLM...")

        self.llm = OllamaLLM(
            model="llama3.2:3b"
        )

        print("\n==============================")
        print("RAG system ready!")
        print("==============================")


    # ========================================================
    # GET CANDIDATES
    # ========================================================

    def get_candidates(self):

        """
        Return all candidates currently indexed.

        Returns:

            {
                candidate_id: candidate_name
            }
        """

        return self.vector_store.get_candidates()


    # ========================================================
    # RETRIEVE
    # ========================================================

    def retrieve(
        self,
        question,
        candidate_id=None
    ):

        print(
            "\nCreating question embedding..."
        )

        query_vector = (
            self.embedding_model
            .create_embeddings(
                [question]
            )[0]
        )

        # ----------------------------------------------------
        # Search
        # ----------------------------------------------------

        print(
            "Searching documents..."
        )

        if candidate_id:

            print(
                f"Searching candidate: "
                f"{candidate_id}"
            )

            results = (
                self.vector_store
                .search_candidate(
                    query_vector,
                    candidate_id,
                    limit=15
                )
            )

        else:

            print(
                "Searching all candidates..."
            )

            results = (
                self.vector_store.search(
                    query_vector,
                    limit=15
                )
            )


        if not results:

            print(
                "No documents retrieved."
            )

            return []


        print(
            f"Retrieved {len(results)} "
            "candidate chunks"
        )


        # ----------------------------------------------------
        # Reranking
        # ----------------------------------------------------

        print(
            "Reranking results..."
        )

        try:

            reranked = (
                self.reranker.rerank(
                    question,
                    results,
                    top_k=8
                )
            )


            if reranked:

                results = reranked


        except Exception as e:

            print(
                f"Reranking warning: {e}"
            )

            # Keep original vector-search results
            # if reranking fails.


        return results


    # ========================================================
    # BUILD CONTEXT
    # ========================================================

    def build_context(
        self,
        results
    ):

        context_parts = []

        sources = []

        seen_text = set()

        seen_sources = set()

        # Maximum approximate characters
        # passed to the local LLM.

        max_context_chars = 18000

        current_chars = 0


        for result in results:

            payload = getattr(
                result,
                "payload",
                {}
            )


            if not payload:
                continue


            text = payload.get(
                "text",
                ""
            )


            document_name = payload.get(
                "document_name",
                "Unknown"
            )


            page_number = payload.get(
                "page_number",
                "Unknown"
            )


            candidate_name = payload.get(
                "candidate_name",
                "Unknown Candidate"
            )


            if not text:
                continue


            text = clean_text(
                text
            )


            if not text:
                continue


            # ------------------------------------------------
            # Remove duplicate text
            # ------------------------------------------------

            text_key = text.lower()


            if text_key in seen_text:
                continue


            seen_text.add(
                text_key
            )


            # ------------------------------------------------
            # Build context block
            # ------------------------------------------------

            block = (

                "\n"

                f"CANDIDATE: "
                f"{candidate_name}\n"

                f"DOCUMENT: "
                f"{document_name}\n"

                f"PAGE: "
                f"{page_number}\n"

                f"CONTENT:\n"

                f"{text}\n"

                "----------------------------------------\n"

            )


            # ------------------------------------------------
            # Context size protection
            # ------------------------------------------------

            if (
                current_chars
                + len(block)
                > max_context_chars
            ):

                break


            context_parts.append(
                block
            )


            current_chars += len(
                block
            )


            # ------------------------------------------------
            # Source
            # ------------------------------------------------

            source_key = (

                document_name,

                page_number

            )


            if source_key not in seen_sources:

                seen_sources.add(
                    source_key
                )


                score = getattr(
                    result,
                    "score",
                    0
                )


                try:

                    score = round(
                        float(score),
                        3
                    )

                except Exception:

                    score = 0


                sources.append(

                    {

                        "candidate":
                            candidate_name,

                        "document":
                            document_name,

                        "page":
                            page_number,

                        "score":
                            score

                    }

                )


        context = "\n".join(
            context_parts
        )


        return context, sources


    # ========================================================
    # ASK
    # ========================================================

    def ask(
        self,
        question,
        candidate_id=None
    ):

        question = normalize_question(
            question
        )


        if not question:

            return (
                "Please enter a question.",
                []
            )


        # ----------------------------------------------------
        # Retrieve
        # ----------------------------------------------------

        results = self.retrieve(

            question,

            candidate_id

        )


        if not results:

            return (

                "I could not find relevant "
                "information in the selected CV.",

                []

            )


        # ----------------------------------------------------
        # Build context
        # ----------------------------------------------------

        context, sources = (
            self.build_context(
                results
            )
        )


        if not context:

            return (

                "The selected CV does not contain "
                "enough information to answer "
                "this question.",

                sources

            )


        # ----------------------------------------------------
        # Generate answer
        # ----------------------------------------------------

        print(
            "Generating answer with Ollama..."
        )


        answer = self.llm.generate(

            question=question,

            context=context

        )


        return answer, sources


    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):

        try:

            self.vector_store.close()

        except Exception:

            pass


# ============================================================
# PRINT CANDIDATES
# ============================================================

def print_candidates(
    candidates
):

    print(
        "\n=============================="
    )

    print(
        "AVAILABLE CANDIDATES"
    )

    print(
        "=============================="
    )


    if not candidates:

        print(
            "No candidates found."
        )

        return


    for number, (
        candidate_id,
        candidate_name
    ) in enumerate(
        candidates.items(),
        start=1
    ):

        print(
            f"\n[{number}] "
            f"{candidate_name}"
        )

        print(
            f"    ID: {candidate_id}"
        )


# ============================================================
# PRINT SOURCES
# ============================================================

def print_sources(
    sources
):

    print(
        "\n===================="
    )

    print(
        "SOURCES"
    )

    print(
        "===================="
    )


    if not sources:

        print(
            "No sources found."
        )

        return


    for source in sources:

        print(

            f"""

Candidate: {source.get(
    'candidate',
    'Unknown'
)}

Document: {source.get(
    'document',
    'Unknown'
)}

Page: {source.get(
    'page',
    'Unknown'
)}

Score: {source.get(
    'score',
    0
)}

---------------------

"""

        )


# ============================================================
# MAIN
# ============================================================

def main():

    rag = None


    try:

        rag = RAGSystem()


        # ----------------------------------------------------
        # Get candidates
        # ----------------------------------------------------

        candidates = (
            rag.get_candidates()
        )


        if not candidates:

            print(
                "\nNo indexed candidates found."
            )

            return


        print_candidates(
            candidates
        )


        # ----------------------------------------------------
        # Select candidate
        # ----------------------------------------------------

        candidate_ids = list(
            candidates.keys()
        )


        # If only one candidate exists,
        # automatically select it.

        if len(candidate_ids) == 1:

            selected_candidate_id = (
                candidate_ids[0]
            )

            selected_candidate_name = (
                candidates[
                    selected_candidate_id
                ]
            )


            print(
                "\nOnly one candidate found."
            )

            print(
                f"Using: "
                f"{selected_candidate_name}"
            )


        else:

            while True:

                choice = input(
                    "\nSelect candidate number: "
                ).strip()


                try:

                    number = int(
                        choice
                    )


                    if (
                        1
                        <= number
                        <= len(candidate_ids)
                    ):

                        selected_candidate_id = (
                            candidate_ids[
                                number - 1
                            ]
                        )

                        selected_candidate_name = (
                            candidates[
                                selected_candidate_id
                            ]
                        )

                        break


                except ValueError:

                    pass


                print(
                    "Invalid selection. "
                    "Please enter a valid number."
                )


        print(
            "\n=============================="
        )

        print(
            "SELECTED CANDIDATE"
        )

        print(
            "=============================="
        )

        print(
            selected_candidate_name
        )

        print(
            f"ID: {selected_candidate_id}"
        )


        # ----------------------------------------------------
        # Question loop
        # ----------------------------------------------------

        while True:

            question = input(

                "\nAsk your question "
                "(type exit to stop): "

            ).strip()


            # ------------------------------------------------
            # Exit
            # ------------------------------------------------

            if question.lower() in {

                "exit",

                "quit",

                "q"

            }:

                print(
                    "\nExiting RAG system..."
                )

                break


            if not question:

                print(
                    "Please enter a question."
                )

                continue


            # ------------------------------------------------
            # Ask
            # ------------------------------------------------

            print(
                "\nCreating answer..."
            )


            answer, sources = rag.ask(

                question,

                candidate_id=
                    selected_candidate_id

            )


            # ------------------------------------------------
            # Final answer
            # ------------------------------------------------

            print(
                "\n===================="
            )

            print(
                "FINAL ANSWER"
            )

            print(
                "===================="
            )


            print(
                answer
            )


            # ------------------------------------------------
            # Sources
            # ------------------------------------------------

            print_sources(
                sources
            )


    except KeyboardInterrupt:

        print(
            "\n\nProgram stopped by user."
        )


    except Exception as e:

        print(
            "\n=============================="
        )

        print(
            "ERROR"
        )

        print(
            "=============================="
        )

        print(
            str(e)
        )


    finally:

        if rag is not None:

            rag.close()


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()