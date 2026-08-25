from pathlib import Path
import re

from qdrant_client import QdrantClient

from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
)


class VectorStore:

    # ========================================================
    # INITIALIZE
    # ========================================================

    def __init__(self):

        print("Initializing Vector Store...")

        self.path = Path(
            "data/qdrant"
        )

        self.path.mkdir(
            parents=True,
            exist_ok=True
        )

        self.collection_name = "cv_documents"

        self.client = QdrantClient(
            path=str(self.path)
        )

        self.create_collection()

        print(
            "Vector Store ready!"
        )


    # ========================================================
    # CREATE COLLECTION
    # ========================================================

    def create_collection(self):

        collections = [

            c.name

            for c in self.client
            .get_collections()
            .collections

        ]

        if self.collection_name not in collections:

            print(
                "Creating Qdrant collection..."
            )

            self.client.create_collection(

                collection_name=
                    self.collection_name,

                vectors_config=
                    VectorParams(

                        size=384,

                        distance=
                            Distance.COSINE

                    )

            )

            print(
                "Collection created!"
            )


    # ========================================================
    # CREATE CANDIDATE ID
    # ========================================================

    @staticmethod
    def create_candidate_id(
        candidate_name
    ):

        """
        Convert candidate/document name into
        a stable identifier.

        Example:

        Zakir Hussain CV.pdf

        becomes:

        zakir_hussain_cv
        """

        name = str(
            candidate_name
        )

        # Remove extension

        name = re.sub(
            r"\.pdf$",
            "",
            name,
            flags=re.IGNORECASE
        )

        # Replace non-alphanumeric characters

        name = re.sub(
            r"[^a-zA-Z0-9]+",
            "_",
            name
        )

        # Remove leading/trailing underscores

        name = name.strip(
            "_"
        )

        # Lowercase

        name = name.lower()

        return name


    # ========================================================
    # ADD VECTORS
    # ========================================================

    def add_vectors(

        self,

        vectors,

        documents,

        candidate_id=None,

        candidate_name=None

    ):

        """
        Add vectors belonging to a candidate.

        If candidate_id/name are not provided, they are
        automatically derived from the document metadata.
        """

        # ----------------------------------------------------
        # Determine candidate name
        # ----------------------------------------------------

        if not candidate_name:

            if documents:

                first_metadata = documents[0].get(
                    "metadata",
                    {}
                )

                candidate_name = first_metadata.get(
                    "source",
                    "Unknown Candidate"
                )

            else:

                candidate_name = (
                    "Unknown Candidate"
                )


        # ----------------------------------------------------
        # Determine candidate ID
        # ----------------------------------------------------

        if not candidate_id:

            candidate_id = (
                self.create_candidate_id(
                    candidate_name
                )
            )


        print(
            f"Candidate: {candidate_name}"
        )

        print(
            f"Candidate ID: {candidate_id}"
        )


        points = []


        # ====================================================
        # CREATE POINTS
        # ====================================================

        for i, vector in enumerate(
            vectors
        ):

            doc = documents[i]

            metadata = doc.get(
                "metadata",
                {}
            )


            if not isinstance(
                metadata,
                dict
            ):

                metadata = {}


            # ------------------------------------------------
            # Document name
            # ------------------------------------------------

            document_name = metadata.get(
                "source",
                candidate_name
            )


            # ------------------------------------------------
            # Page number
            # ------------------------------------------------

            page_number = metadata.get(
                "page",
                "Unknown"
            )


            # ------------------------------------------------
            # Payload
            # ------------------------------------------------

            payload = {

                "text":
                    doc.get(
                        "text",
                        ""
                    ),

                "document_name":
                    document_name,

                "page_number":
                    page_number,

                "candidate_id":
                    candidate_id,

                "candidate_name":
                    candidate_name

            }


            # ------------------------------------------------
            # Point ID
            # ------------------------------------------------

            #
            # DO NOT use i.
            #
            # Every vector needs a unique ID so another
            # candidate cannot overwrite it.
            #

            import uuid

            point_id = str(
                uuid.uuid4()
            )


            points.append(

                PointStruct(

                    id=point_id,

                    vector=vector,

                    payload=payload

                )

            )


        # ====================================================
        # INSERT
        # ====================================================

        self.client.upsert(

            collection_name=
                self.collection_name,

            points=points

        )


        print(
            f"{len(points)} vectors inserted "
            f"into Qdrant"
        )


        return {

            "candidate_id":
                candidate_id,

            "candidate_name":
                candidate_name,

            "vectors":
                len(points)

        }


    # ========================================================
    # SEARCH ALL
    # ========================================================

    def search(

        self,

        query_vector,

        limit=5

    ):

        results = self.client.query_points(

            collection_name=
                self.collection_name,

            query=query_vector,

            limit=limit

        )

        return results.points


    # ========================================================
    # SEARCH SPECIFIC CANDIDATE
    # ========================================================

    def search_candidate(

        self,

        query_vector,

        candidate_id,

        limit=5

    ):

        candidate_filter = Filter(

            must=[

                FieldCondition(

                    key="candidate_id",

                    match=MatchValue(
                        value=candidate_id
                    )

                )

            ]

        )


        results = self.client.query_points(

            collection_name=
                self.collection_name,

            query=query_vector,

            query_filter=
                candidate_filter,

            limit=limit

        )


        return results.points


    # ========================================================
    # GET CANDIDATES
    # ========================================================

    def get_candidates(self):

        """
        Return:

            {
                candidate_id: candidate_name
            }
        """

        candidates = {}

        offset = None


        while True:

            result = self.client.scroll(

                collection_name=
                    self.collection_name,

                limit=100,

                offset=offset,

                with_payload=True,

                with_vectors=False

            )


            points, next_offset = result


            for point in points:

                payload = (
                    point.payload or {}
                )


                candidate_id = payload.get(
                    "candidate_id"
                )


                candidate_name = payload.get(
                    "candidate_name"
                )


                if (
                    candidate_id
                    and candidate_name
                ):

                    candidates[
                        candidate_id
                    ] = candidate_name


            if next_offset is None:

                break


            offset = next_offset


        return candidates


    # ========================================================
    # DELETE CANDIDATE
    # ========================================================

    def delete_candidate(

        self,

        candidate_id

    ):

        candidate_filter = Filter(

            must=[

                FieldCondition(

                    key="candidate_id",

                    match=MatchValue(
                        value=candidate_id
                    )

                )

            ]

        )


        self.client.delete(

            collection_name=
                self.collection_name,

            points_selector=
                candidate_filter

        )


    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):

        try:

            self.client.close()

        except Exception:

            pass