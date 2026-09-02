"""
Enterprise Agentic RAG
Search Engine

Responsibilities:
- Create query embeddings
- Search Qdrant
- Search within a specific candidate
- Expand CV-related queries
- Merge duplicate results
- Clean retrieved results
- Return candidates in the format expected by main_rag.py
"""

from app.retrieval.embedding import EmbeddingModel
from app.retrieval.vector_store import VectorStore


class SearchEngine:

    # ============================================================
    # INITIALIZE
    # ============================================================

    def __init__(self):

        print("Initializing search engine...")

        # --------------------------------------------------------
        # Embedding model
        # --------------------------------------------------------

        self.embedding_model = EmbeddingModel()

        # --------------------------------------------------------
        # Vector store
        # --------------------------------------------------------

        self.vector_store = VectorStore()

        print("Search engine ready!")

    # ============================================================
    # CREATE QUERY EMBEDDING
    # ============================================================

    def _create_query_embedding(
        self,
        query
    ):

        if query is None:
            return None

        query = str(query).strip()

        if not query:
            return None

        print(
            "Creating query embedding..."
        )

        embeddings = (
            self.embedding_model.create_embeddings(
                [query]
            )
        )

        if embeddings is None:
            return None

        try:

            if len(embeddings) == 0:
                return None

        except TypeError:

            return None

        return embeddings[0]

    # ============================================================
    # QUERY EXPANSION
    # ============================================================

    def _expand_query(
        self,
        query
    ):
        """
        Expand common CV questions.

        This helps semantic retrieval when the wording of the
        question differs from the wording used in the CV.
        """

        query = str(
            query
        ).strip()

        if not query:
            return []

        lower_query = query.lower()

        queries = [
            query
        ]

        # ========================================================
        # EDUCATION / QUALIFICATION
        # ========================================================

        education_keywords = [

            "education",
            "educational",
            "qualification",
            "qualifications",
            "degree",
            "degrees",
            "academic",
            "academics",
            "university",
            "college",
            "school",
            "study",
            "studies",
            "highest qualification",
            "highest degree",
            "educational background",
            "academic background",

        ]

        if any(
            keyword in lower_query
            for keyword in education_keywords
        ):

            queries.extend(
                [

                    "What is the candidate's highest qualification?",

                    "What is the candidate's highest degree?",

                    "What is the candidate's educational background?",

                    "What degrees and qualifications does the candidate have?",

                    "What is the candidate's academic background?",

                    "Which university or college did the candidate attend?",

                ]
            )

        # ========================================================
        # PROFESSIONAL EXPERIENCE
        # ========================================================

        experience_keywords = [

            "experience",
            "work experience",
            "professional experience",
            "employment",
            "job",
            "jobs",
            "work history",
            "career",
            "employer",
            "employed",
            "position",
            "positions",
            "role",
            "roles",

        ]

        if any(
            keyword in lower_query
            for keyword in experience_keywords
        ):

            queries.extend(
                [

                    "What professional experience does the candidate have?",

                    "What jobs and positions has the candidate held?",

                    "What is the candidate's work experience?",

                    "Where has the candidate worked?",

                    "What employment history does the candidate have?",

                ]
            )

        # ========================================================
        # PROJECTS
        # ========================================================

        project_keywords = [

            "project",
            "projects",
            "project work",
            "project experience",
            "application",
            "applications",
            "system",
            "systems",
            "built",
            "developed",
            "developed projects",

        ]

        if any(
            keyword in lower_query
            for keyword in project_keywords
        ):

            queries.extend(
                [

                    "What projects has the candidate worked on?",

                    "What projects has the candidate developed?",

                    "What applications or systems has the candidate built?",

                    "Describe the candidate's projects.",

                ]
            )

        # ========================================================
        # TECHNICAL SKILLS
        # ========================================================

        skill_keywords = [

            "skill",
            "skills",
            "technical skill",
            "technical skills",
            "professional skill",
            "professional skills",
            "technology",
            "technologies",
            "tools",
            "programming",
            "programming language",
            "programming languages",
            "technical background",

        ]

        if any(
            keyword in lower_query
            for keyword in skill_keywords
        ):

            queries.extend(
                [

                    "What technical skills does the candidate have?",

                    "What professional skills does the candidate have?",

                    "What programming languages and technologies does the candidate know?",

                    "What tools and technologies has the candidate used?",

                ]
            )

        # ========================================================
        # CERTIFICATES / TRAINING
        # ========================================================

        certificate_keywords = [

            "certificate",
            "certificates",
            "certification",
            "certifications",
            "training",
            "trainings",
            "course",
            "courses",

        ]

        if any(
            keyword in lower_query
            for keyword in certificate_keywords
        ):

            queries.extend(
                [

                    "What certificates does the candidate have?",

                    "What certifications has the candidate completed?",

                    "What training or courses has the candidate completed?",

                ]
            )

        # ========================================================
        # RESEARCH / PUBLICATIONS
        # ========================================================

        research_keywords = [

            "research",
            "publication",
            "publications",
            "paper",
            "papers",
            "thesis",
            "journal",
            "zenodo",

        ]

        if any(
            keyword in lower_query
            for keyword in research_keywords
        ):

            queries.extend(
                [

                    "What research publications does the candidate have?",

                    "What research work has the candidate completed?",

                    "What thesis has the candidate completed?",

                    "What papers has the candidate published?",

                ]
            )

        # ========================================================
        # REMOVE DUPLICATES
        # ========================================================

        unique_queries = []

        seen = set()

        for item in queries:

            normalized = item.lower().strip()

            if normalized in seen:
                continue

            seen.add(
                normalized
            )

            unique_queries.append(
                item
            )

        return unique_queries

    # ============================================================
    # SEARCH ONE CANDIDATE
    # ============================================================

    def search_candidate(
        self,
        query,
        candidate_id,
        limit=5
    ):
        """
        Search only inside one candidate's CV.

        IMPORTANT:
        Uses VectorStore.search_candidate().
        """

        if not query:
            return []

        if not candidate_id:
            return []

        print(
            f"Searching candidate: {candidate_id}"
        )

        query_vector = (
            self._create_query_embedding(
                query
            )
        )

        if query_vector is None:
            return []

        print(
            "Searching candidate documents..."
        )

        # --------------------------------------------------------
        # IMPORTANT:
        # Do NOT replace this with vector_store.search().
        # Your VectorStore has a dedicated search_candidate()
        # method.
        # --------------------------------------------------------

        results = (
            self.vector_store.search_candidate(

                query_vector,

                candidate_id,

                limit=limit

            )
        )

        if results is None:
            return []

        try:

            return list(
                results
            )

        except TypeError:

            return [
                results
            ]

    # ============================================================
    # SEARCH ALL DOCUMENTS
    # ============================================================

    def search(
        self,
        query,
        limit=5
    ):
        """
        Search all indexed documents.
        """

        if not query:
            return []

        print(
            "Searching documents..."
        )

        query_vector = (
            self._create_query_embedding(
                query
            )
        )

        if query_vector is None:
            return []

        results = (
            self.vector_store.search(

                query_vector,

                limit=limit

            )
        )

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

        return self._clean_results(
            results
        )

    # ============================================================
    # EXPANDED CANDIDATE SEARCH
    # ============================================================

    def search_candidate_expanded(
        self,
        query,
        candidate_id,
        limit=5
    ):
        """
        Search one candidate using the original question plus
        related semantic queries.
        """

        if not query:
            return []

        if not candidate_id:
            return []

        queries = (
            self._expand_query(
                query
            )
        )

        all_results = []

        # --------------------------------------------------------
        # Search every expanded query
        # --------------------------------------------------------

        for search_query in queries:

            print(
                f"Candidate search query: "
                f"{search_query}"
            )

            results = (
                self.search_candidate(

                    search_query,

                    candidate_id,

                    limit=limit

                )
            )

            if results:

                all_results.append(
                    results
                )

        # --------------------------------------------------------
        # Merge duplicate chunks
        # --------------------------------------------------------

        merged_results = (
            self._merge_results(
                all_results
            )
        )

        # --------------------------------------------------------
        # Clean
        # --------------------------------------------------------

        merged_results = (
            self._clean_results(
                merged_results
            )
        )

        # --------------------------------------------------------
        # Sort
        # --------------------------------------------------------

        merged_results.sort(
            key=self._get_score,
            reverse=True
        )

        return merged_results[:limit]

    # ============================================================
    # MAIN EXPANDED SEARCH
    # ============================================================

    def search_candidate_with_expansion(
        self,
        query,
        candidate_id,
        limit=5
    ):
        """
        Main expanded search interface.
        """

        return (
            self.search_candidate_expanded(

                query,

                candidate_id,

                limit=limit

            )
        )

    # ============================================================
    # MERGE RESULTS
    # ============================================================

    def _merge_results(
        self,
        result_groups
    ):

        if not result_groups:
            return []

        merged = {}

        for results in result_groups:

            if not results:
                continue

            for result in results:

                if result is None:
                    continue

                # ------------------------------------------------
                # Qdrant point ID
                # ------------------------------------------------

                result_id = getattr(
                    result,
                    "id",
                    None
                )

                # ------------------------------------------------
                # Fallback identifier
                # ------------------------------------------------

                if result_id is None:

                    payload = getattr(
                        result,
                        "payload",
                        {}
                    )

                    if not isinstance(
                        payload,
                        dict
                    ):

                        payload = {}

                    result_id = (

                        payload.get(
                            "document_id"
                        ),

                        payload.get(
                            "page_number"
                        ),

                        payload.get(
                            "chunk_index"
                        ),

                        payload.get(
                            "text",
                            ""
                        )

                    )

                current_score = (
                    self._get_score(
                        result
                    )
                )

                # ------------------------------------------------
                # Keep highest-scoring duplicate
                # ------------------------------------------------

                if result_id not in merged:

                    merged[
                        result_id
                    ] = result

                else:

                    previous_score = (
                        self._get_score(
                            merged[
                                result_id
                            ]
                        )
                    )

                    if current_score > previous_score:

                        merged[
                            result_id
                        ] = result

        return list(
            merged.values()
        )

    # ============================================================
    # CLEAN RESULTS
    # ============================================================

    def _clean_results(
        self,
        results
    ):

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

        filtered_results = []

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

            filtered_results.append(
                result
            )

        filtered_results.sort(
            key=self._get_score,
            reverse=True
        )

        return filtered_results

    # ============================================================
    # GET SCORE
    # ============================================================

    def _get_score(
        self,
        result
    ):

        score = getattr(
            result,
            "score",
            0.0
        )

        try:

            return float(
                score
            )

        except Exception:

            return 0.0

    # ============================================================
    # GET CANDIDATES
    # ============================================================

    def get_candidates(self):
        """
        Return candidates as a dictionary.

        This is IMPORTANT because main_rag.py currently uses:

            candidates.items()

        Expected format:

            {
                "zakir_hussain_cv": "Zakir Hussain"
            }
        """

        candidates = (
            self.vector_store
            .get_candidates()
        )

        if candidates is None:
            return {}

        # --------------------------------------------------------
        # Normal dictionary returned by VectorStore
        # --------------------------------------------------------

        if isinstance(
            candidates,
            dict
        ):

            return candidates

        # --------------------------------------------------------
        # Compatibility with list format
        # --------------------------------------------------------

        if isinstance(
            candidates,
            list
        ):

            normalized = {}

            for candidate in candidates:

                # ----------------------------------------------
                # Dictionary candidate
                # ----------------------------------------------

                if isinstance(
                    candidate,
                    dict
                ):

                    candidate_id = candidate.get(
                        "candidate_id",
                        candidate.get(
                            "id",
                            ""
                        )
                    )

                    candidate_name = candidate.get(
                        "candidate_name",
                        candidate.get(
                            "name",
                            "Unknown"
                        )
                    )

                    if candidate_id:

                        normalized[
                            str(candidate_id)
                        ] = str(
                            candidate_name
                        )

                # ----------------------------------------------
                # Tuple/list candidate
                # ----------------------------------------------

                elif isinstance(
                    candidate,
                    (tuple, list)
                ):

                    if len(candidate) >= 2:

                        normalized[
                            str(candidate[0])
                        ] = str(
                            candidate[1]
                        )

                # ----------------------------------------------
                # String candidate
                # ----------------------------------------------

                elif isinstance(
                    candidate,
                    str
                ):

                    normalized[
                        candidate
                    ] = candidate

            return normalized

        return {}

    # ============================================================
    # PRINT RESULTS
    # ============================================================

    def print_results(
        self,
        results
    ):

        print()

        print(
            "============================================================"
        )

        print(
            "SEARCH RESULTS"
        )

        print(
            "============================================================"
        )

        if not results:

            print(
                "No results found."
            )

            return

        for index, result in enumerate(
            results,
            start=1
        ):

            payload = getattr(
                result,
                "payload",
                {}
            )

            if not isinstance(
                payload,
                dict
            ):

                payload = {}

            print()

            print(
                f"Result #{index}"
            )

            print(
                "Score:",
                self._get_score(
                    result
                )
            )

            print(
                "Candidate:",
                payload.get(
                    "candidate_name",
                    "Unknown"
                )
            )

            print(
                "Document:",
                payload.get(
                    "document_name",
                    payload.get(
                        "filename",
                        "Unknown"
                    )
                )
            )

            print(
                "Page:",
                payload.get(
                    "page_number",
                    "Unknown"
                )
            )

            print()

            print(
                payload.get(
                    "text",
                    ""
                )
            )

    # ============================================================
    # CLOSE
    # ============================================================

    def close(self):

        try:

            self.vector_store.close()

        except Exception:

            pass


# ================================================================
# MAIN TEST
# ================================================================

if __name__ == "__main__":

    print()

    print(
        "============================================================"
    )

    print(
        "SEARCH ENGINE TEST"
    )

    print(
        "============================================================"
    )

    search_engine = None

    try:

        # --------------------------------------------------------
        # Initialize
        # --------------------------------------------------------

        search_engine = SearchEngine()

        # --------------------------------------------------------
        # Get candidates
        # --------------------------------------------------------

        print()

        print(
            "============================================================"
        )

        print(
            "AVAILABLE CANDIDATES"
        )

        print(
            "============================================================"
        )

        candidates = (
            search_engine
            .get_candidates()
        )

        if not candidates:

            print(
                "No candidates found."
            )

        else:

            for (

                candidate_id,

                candidate_name

            ) in candidates.items():

                print()

                print(
                    f"Candidate: "
                    f"{candidate_name}"
                )

                print(
                    f"ID: "
                    f"{candidate_id}"
                )

            # ----------------------------------------------------
            # Select first candidate
            # ----------------------------------------------------

            candidate_id = next(
                iter(
                    candidates
                )
            )

            candidate_name = (
                candidates[
                    candidate_id
                ]
            )

            print()

            print(
                "============================================================"
            )

            print(
                "SELECTED CANDIDATE"
            )

            print(
                "============================================================"
            )

            print(
                candidate_name
            )

            print(
                "ID:",
                candidate_id
            )

            # ----------------------------------------------------
            # Test questions
            # ----------------------------------------------------

            test_questions = [

                "What is the candidate's highest qualification?",

                "What professional experience does the candidate have?",

                "What projects has the candidate worked on?",

                "What technical skills does the candidate have?",

                "Does the candidate have experience with Java?",

            ]

            for question in test_questions:

                print()

                print(
                    "============================================================"
                )

                print(
                    "QUESTION"
                )

                print(
                    "============================================================"
                )

                print(
                    question
                )

                results = (
                    search_engine
                    .search_candidate_with_expansion(

                        question,

                        candidate_id,

                        limit=5

                    )
                )

                search_engine.print_results(
                    results
                )

        print()

        print(
            "============================================================"
        )

        print(
            "SEARCH ENGINE TEST COMPLETE"
        )

        print(
            "============================================================"
        )

    except Exception as e:

        print()

        print(
            "============================================================"
        )

        print(
            "SEARCH ENGINE TEST FAILED"
        )

        print(
            "============================================================"
        )

        print(
            type(e).__name__,
            ":",
            str(e)
        )

        raise

    finally:

        if search_engine is not None:

            search_engine.close()