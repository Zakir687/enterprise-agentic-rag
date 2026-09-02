"""
Main RAG System
AI CV Analyzer

Final replacement for app/main_rag.py

Pipeline:
Question
  -> Query Expansion
  -> Multiple Candidate Searches
  -> Qdrant Candidate Search
  -> CrossEncoder Reranking
  -> Context Construction
  -> Ollama LLM
  -> Answer + Sources
"""

from app.retrieval.search import SearchEngine
from app.retrieval.reranker import Reranker
from app.generation.llm import OllamaLLM


class RAGSystem:
    """Complete RAG orchestration layer for the AI CV Analyzer."""

    def __init__(self):
        print()
        print("==============================")
        print("Initializing RAG system")
        print("==============================")

        print()
        print("Loading embedding model...")
        self.search_engine = SearchEngine()

        print()
        print("Loading reranker...")
        self.reranker = Reranker()

        print()
        print("Loading Ollama LLM...")
        self.llm = OllamaLLM()

        print()
        print("==============================")
        print("RAG system ready!")
        print("==============================")

    # =========================================================
    # CANDIDATES
    # =========================================================

    def get_candidates(self):
        """
        Return candidates in one consistent format:

        [
            {
                "candidate_id": "...",
                "candidate_name": "..."
            }
        ]

        Handles dictionary, list-of-dictionaries and list-of-strings
        returned by different versions of SearchEngine.
        """
        try:
            candidates = self.search_engine.get_candidates()

            if candidates is None:
                return []

            normalized = []

            # Dictionary:
            # {candidate_id: candidate_name}
            if isinstance(candidates, dict):
                for candidate_id, candidate_name in candidates.items():
                    if candidate_id is None:
                        continue

                    normalized.append(
                        {
                            "candidate_id": str(candidate_id),
                            "candidate_name": str(
                                candidate_name or candidate_id
                            ),
                        }
                    )

                return normalized

            # List:
            if isinstance(candidates, list):
                for candidate in candidates:

                    if isinstance(candidate, dict):
                        candidate_id = (
                            candidate.get("candidate_id")
                            or candidate.get("id")
                            or candidate.get("candidateId")
                        )

                        candidate_name = (
                            candidate.get("candidate_name")
                            or candidate.get("name")
                            or candidate.get("candidateName")
                        )

                        if candidate_id:
                            normalized.append(
                                {
                                    "candidate_id": str(candidate_id),
                                    "candidate_name": str(
                                        candidate_name or candidate_id
                                    ),
                                }
                            )

                    elif isinstance(candidate, str):
                        # Some SearchEngine versions return IDs only.
                        normalized.append(
                            {
                                "candidate_id": candidate,
                                "candidate_name": candidate,
                            }
                        )

                return normalized

            return []

        except Exception as e:
            print(f"Could not get candidates: {e}")
            return []

    def _resolve_candidate_id(self, candidate_id=None):
        """Validate a candidate ID or automatically select a sole candidate."""
        candidates = self.get_candidates()

        if not candidates:
            return None

        if candidate_id:
            wanted = str(candidate_id).strip()

            for candidate in candidates:
                if candidate["candidate_id"] == wanted:
                    return wanted

            return None

        if len(candidates) == 1:
            return candidates[0]["candidate_id"]

        return None

    # =========================================================
    # QUERY EXPANSION
    # =========================================================

    def _build_search_queries(self, question):
        """
        Build several retrieval queries.

        The original question is always retained.
        """
        question = str(question).strip()
        q = question.lower()

        queries = [question]

        education_terms = [
            "qualification",
            "qualifications",
            "education",
            "educational",
            "degree",
            "degrees",
            "academic",
            "academics",
            "bachelor",
            "master",
            "phd",
            "doctorate",
            "university",
            "college",
            "highest qualification",
            "highest degree",
        ]

        if any(term in q for term in education_terms):
            queries.extend(
                [
                    "candidate education academic background",
                    "candidate highest qualification highest degree",
                    "candidate degrees bachelor master phd",
                    "candidate university college academic qualifications",
                ]
            )

        experience_terms = [
            "experience",
            "work experience",
            "professional experience",
            "employment",
            "job",
            "jobs",
            "career",
            "worked",
            "working",
            "role",
            "roles",
        ]

        if any(term in q for term in experience_terms):
            queries.extend(
                [
                    "candidate professional work experience employment",
                    "candidate jobs roles positions responsibilities",
                    "candidate career companies organizations work history",
                ]
            )

        skill_terms = [
            "skill",
            "skills",
            "technical",
            "technology",
            "technologies",
            "programming",
            "software",
            "tools",
            "framework",
            "frameworks",
            "library",
            "libraries",
        ]

        if any(term in q for term in skill_terms):
            queries.extend(
                [
                    "candidate technical skills programming tools technologies",
                    "candidate software frameworks libraries technical abilities",
                    "candidate programming languages machine learning data skills",
                ]
            )

        project_terms = [
            "project",
            "projects",
            "built",
            "developed",
            "develop",
            "portfolio",
        ]

        if any(term in q for term in project_terms):
            queries.extend(
                [
                    "candidate projects portfolio work developed",
                    "candidate machine learning projects applications",
                    "candidate project titles descriptions technologies",
                ]
            )

        certification_terms = [
            "certificate",
            "certificates",
            "certification",
            "certifications",
            "training",
            "course",
            "courses",
        ]

        if any(term in q for term in certification_terms):
            queries.extend(
                [
                    "candidate certifications certificates training courses",
                    "candidate professional certifications education training",
                ]
            )

        # Remove duplicates while preserving order.
        result = []
        seen = set()

        for query in queries:
            query = query.strip()
            key = query.lower()

            if query and key not in seen:
                seen.add(key)
                result.append(query)

        return result

    # =========================================================
    # RESULT HELPERS
    # =========================================================

    @staticmethod
    def _payload(result):
        payload = getattr(result, "payload", {})

        if not isinstance(payload, dict):
            return {}

        return payload

    def _result_key(self, result):
        payload = self._payload(result)

        document_id = (
            payload.get("document_id")
            or payload.get("document_name")
            or payload.get("filename")
            or ""
        )

        page_number = (
            payload.get("page_number")
            or payload.get("page")
            or ""
        )

        text = str(payload.get("text", "") or "").strip()

        return (
            str(document_id),
            str(page_number),
            text[:200],
        )

    @staticmethod
    def _is_education_question(question):
        q = str(question).lower()

        terms = [
            "qualification",
            "qualifications",
            "education",
            "educational",
            "degree",
            "degrees",
            "academic",
            "bachelor",
            "master",
            "phd",
            "doctorate",
            "university",
            "college",
        ]

        return any(term in q for term in terms)

    @staticmethod
    def _looks_like_missing_answer(answer):
        q = str(answer or "").lower()

        missing_phrases = [
            "does not provide this information",
            "does not provide enough information",
            "not provided in the cv",
            "not mentioned in the cv",
            "cannot be determined from the cv",
            "information is not available",
        ]

        return any(phrase in q for phrase in missing_phrases)

    # =========================================================
    # RETRIEVAL
    # =========================================================

    def _retrieve_candidates(
        self,
        question,
        candidate_id,
        retrieval_limit=10,
    ):
        print()
        print("Creating retrieval queries...")

        queries = self._build_search_queries(question)

        print(f"Generated {len(queries)} retrieval queries.")

        all_results = []
        seen = set()

        for query in queries:
            print()
            print(f"Searching: {query}")

            try:
                # IMPORTANT:
                # SearchEngine.search_candidate() expects:
                # search_candidate(query, candidate_id, limit=...)
                results = self.search_engine.search_candidate(
                    query,
                    candidate_id,
                    limit=retrieval_limit,
                )
            except TypeError as e:
                # Compatibility fallback for an older SearchEngine signature.
                print(f"Primary search call failed: {e}")

                try:
                    results = self.search_engine.search_candidate(
                        query=query,
                        candidate=candidate_id,
                        limit=retrieval_limit,
                    )
                except Exception as fallback_error:
                    print(f"Search failed: {fallback_error}")
                    continue

            except Exception as e:
                print(f"Search failed for query: {e}")
                continue

            if not results:
                continue

            for result in results:
                key = self._result_key(result)

                if key in seen:
                    continue

                seen.add(key)
                all_results.append(result)

        return all_results

    # =========================================================
    # CONTEXT
    # =========================================================

    def _build_context(self, results, candidate_id, question):
        context_parts = []
        sources = []
        seen_sources = set()

        for index, result in enumerate(results, start=1):
            payload = self._payload(result)

            text = str(payload.get("text", "") or "").strip()

            if not text:
                continue

            candidate_name = (
                payload.get("candidate_name")
                or "Unknown Candidate"
            )

            filename = (
                payload.get("document_name")
                or payload.get("filename")
                or "Unknown Document"
            )

            page_number = (
                payload.get("page_number")
                or payload.get("page")
            )

            document_id = (
                payload.get("document_id")
                or filename
            )

            context_parts.append(
                f"""
SOURCE {index}

CANDIDATE:
{candidate_name}

DOCUMENT:
{filename}

PAGE:
{page_number if page_number is not None else "Unknown"}

CONTENT:
{text}
""".strip()
            )

            raw_score = getattr(result, "score", None)

            try:
                score = float(raw_score)
            except Exception:
                score = None

            source_key = (
                str(document_id),
                str(page_number)
                if page_number is not None
                else "unknown",
            )

            if source_key not in seen_sources:
                seen_sources.add(source_key)

                sources.append(
                    {
                        "candidate_name": candidate_name,
                        "candidate_id": payload.get(
                            "candidate_id",
                            candidate_id,
                        ),
                        "document_name": filename,
                        "document_id": document_id,
                        "page_number": page_number,
                        "score": score,
                    }
                )

        # For education questions, keeping all retrieved chunks is deliberate.
        # It prevents a reranker from hiding the page containing the degree.
        if self._is_education_question(question):
            header = """
IMPORTANT RETRIEVAL NOTE:
This is an education/qualification question.
Consider ALL sources below before deciding the answer.
If multiple degrees are listed, identify the highest qualification
only from the supplied CV content.
Do not invent a degree, institution, date, or field.
""".strip()
        else:
            header = """
IMPORTANT RETRIEVAL NOTE:
Use only the supplied CV content.
Do not invent facts that are not present in the sources.
""".strip()

        context = header + "\n\n" + "\n\n".join(context_parts)

        return context, sources

    # =========================================================
    # ASK
    # =========================================================

    def ask(
        self,
        question,
        candidate_id=None,
        top_k=4,
        retrieval_limit=10,
    ):
        if question is None:
            return "Please enter a question.", []

        question = str(question).strip()

        if not question:
            return "Please enter a question.", []

        candidate_id = self._resolve_candidate_id(candidate_id)

        if not candidate_id:
            candidates = self.get_candidates()

            if not candidates:
                return "No candidates are currently indexed.", []

            return (
                "Please select a candidate before asking a question.",
                [],
            )

        print()
        print(f"Searching candidate: {candidate_id}")

        print()
        print("Creating answer...")

        retrieved_results = self._retrieve_candidates(
            question=question,
            candidate_id=candidate_id,
            retrieval_limit=retrieval_limit,
        )

        print()
        print(
            f"Retrieved {len(retrieved_results)} "
            "unique candidate chunks."
        )

        if not retrieved_results:
            return "The CV does not provide this information.", []

        # ---------------------------------------------------------
        # RERANK
        # ---------------------------------------------------------

        print()
        print("Reranking results...")

        try:
            reranked_results = self.reranker.rerank(
                question,
                retrieved_results,
                top_k=top_k,
            )
        except Exception as e:
            print(f"Reranking error: {e}")
            reranked_results = retrieved_results[:top_k]

        if not reranked_results:
            return "The CV does not provide this information.", []

        # ---------------------------------------------------------
        # IMPORTANT:
        # Education questions need broad evidence.
        # If the CV is small, use every retrieved chunk rather than
        # allowing the reranker to hide the education section.
        # ---------------------------------------------------------

        if self._is_education_question(question):
            final_results = retrieved_results
        else:
            final_results = reranked_results

        print()
        print(
            f"Reranking successful. "
            f"Using {len(final_results)} results."
        )

        context, sources = self._build_context(
            final_results,
            candidate_id,
            question,
        )

        if not context.strip():
            return "The CV does not provide this information.", sources

        # ---------------------------------------------------------
        # LLM
        # ---------------------------------------------------------

        print()
        print("Generating answer with Ollama...")

        try:
            answer = self.llm.generate(
                question=question,
                context=context,
            )
        except Exception as e:
            print(f"LLM generation error: {e}")
            answer = f"Error generating answer: {e}"

        # ---------------------------------------------------------
        # ONE SAFE FALLBACK:
        # If the small model says information is missing for an
        # education question, retry with ALL retrieved CV chunks.
        # ---------------------------------------------------------

        if (
            self._is_education_question(question)
            and self._looks_like_missing_answer(answer)
            and len(retrieved_results) > len(final_results)
        ):
            print()
            print(
                "Education answer was inconclusive. "
                "Retrying with all retrieved CV content..."
            )

            full_context, _ = self._build_context(
                retrieved_results,
                candidate_id,
                question,
            )

            try:
                retry_answer = self.llm.generate(
                    question=question,
                    context=full_context,
                )

                if retry_answer and not self._looks_like_missing_answer(
                    retry_answer
                ):
                    answer = retry_answer

            except Exception as e:
                print(f"Fallback generation failed: {e}")

        return answer, sources

    # =========================================================
    # RETRIEVE WITHOUT LLM
    # =========================================================

    def retrieve(
        self,
        question,
        candidate_id=None,
        top_k=4,
        retrieval_limit=10,
    ):
        if not question:
            return []

        candidate_id = self._resolve_candidate_id(candidate_id)

        if not candidate_id:
            return []

        results = self._retrieve_candidates(
            question=question,
            candidate_id=candidate_id,
            retrieval_limit=retrieval_limit,
        )

        if not results:
            return []

        try:
            if self._is_education_question(question):
                return results

            return self.reranker.rerank(
                question,
                results,
                top_k=top_k,
            )
        except Exception:
            return results[:top_k]

    # =========================================================
    # CLOSE
    # =========================================================

    def close(self):
        try:
            if self.search_engine:
                self.search_engine.close()
        except Exception:
            pass


# =============================================================
# DIRECT TEST
# =============================================================

if __name__ == "__main__":
    rag = None

    try:
        print()
        print("=" * 60)
        print("RAG SYSTEM TEST")
        print("=" * 60)

        rag = RAGSystem()

        candidates = rag.get_candidates()

        print()
        print("=" * 60)
        print("AVAILABLE CANDIDATES")
        print("=" * 60)

        if not candidates:
            print("No candidates found.")
            raise SystemExit(0)

        for candidate in candidates:
            print()
            print(f"Candidate: {candidate['candidate_name']}")
            print(f"ID: {candidate['candidate_id']}")

        # Automatically test the first indexed candidate.
        candidate_id = candidates[0]["candidate_id"]

        print()
        print("=" * 60)
        print("SELECTED CANDIDATE")
        print("=" * 60)

        selected = next(
            (
                c for c in candidates
                if c["candidate_id"] == candidate_id
            ),
            None,
        )

        if selected:
            print(f"Candidate: {selected['candidate_name']}")
            print(f"ID: {selected['candidate_id']}")

        # -----------------------------------------------------
        # FINAL TEST QUESTION
        # -----------------------------------------------------
        # Change ONLY this line when you want to test another
        # question. The Streamlit application is not affected.
        question = "What is the candidate's highest qualification?"

        print()
        print("=" * 60)
        print("QUESTION")
        print("=" * 60)
        print(question)

        answer, sources = rag.ask(
            question,
            candidate_id=candidate_id,
            top_k=4,
            retrieval_limit=10,
        )

        print()
        print("=" * 60)
        print("FINAL ANSWER")
        print("=" * 60)
        print(answer)

        print()
        print("=" * 60)
        print("SOURCES")
        print("=" * 60)

        if not sources:
            print("No sources returned.")
        else:
            for source in sources:
                print()
                print(
                    "Candidate:",
                    source.get("candidate_name", "Unknown"),
                )
                print(
                    "Document:",
                    source.get("document_name", "Unknown"),
                )
                print(
                    "Page:",
                    source.get("page_number", "Unknown"),
                )
                print(
                    "Score:",
                    source.get("score", "Unknown"),
                )

        print()
        print("=" * 60)
        print("RAG SYSTEM TEST COMPLETE")
        print("=" * 60)

    except Exception as e:
        print()
        print("=" * 60)
        print("RAG SYSTEM TEST FAILED")
        print("=" * 60)
        print(f"{type(e).__name__}: {e}")
        raise

    finally:
        if rag:
            rag.close()
