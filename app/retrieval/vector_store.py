"""
Qdrant Cloud Vector Store
AI CV Analyzer

Provides:
- Qdrant Cloud connection
- Collection creation
- Payload indexes
- Vector insertion
- Vector search
- Candidate-specific search
- Candidate listing
- Candidate/document deletion
- Collection statistics
"""

from pathlib import Path
import os
import uuid

from dotenv import load_dotenv

from qdrant_client import QdrantClient
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    PayloadSchemaType,
)


# ============================================================
# PROJECT ROOT / ENVIRONMENT
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(
    dotenv_path=ENV_FILE,
    override=True
)


# ============================================================
# CONFIGURATION
# ============================================================

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

COLLECTION_NAME = "cv_documents"

VECTOR_SIZE = 384

DISTANCE = Distance.COSINE


# ============================================================
# VALIDATE ENVIRONMENT
# ============================================================

if not QDRANT_URL:

    raise ValueError(
        f"QDRANT_URL is not set.\n"
        f"Expected .env file at:\n{ENV_FILE}"
    )


if not QDRANT_API_KEY:

    raise ValueError(
        f"QDRANT_API_KEY is not set.\n"
        f"Expected .env file at:\n{ENV_FILE}"
    )


# ============================================================
# VECTOR STORE
# ============================================================

class VectorStore:

    # ========================================================
    # INITIALIZE
    # ========================================================

    def __init__(self):

        print(
            "Initializing Qdrant Cloud Vector Store..."
        )

        print(
            f"Connecting to Qdrant Cloud: "
            f"{QDRANT_URL}"
        )

        self.client = QdrantClient(

            url=QDRANT_URL,

            api_key=QDRANT_API_KEY,

            timeout=60,

        )

        # ----------------------------------------------------
        # Test connection
        # ----------------------------------------------------

        try:

            self.client.get_collections()

            print(
                "Qdrant Cloud connection successful!"
            )

        except Exception as e:

            print(
                "Qdrant Cloud connection failed."
            )

            raise RuntimeError(
                f"Could not connect to Qdrant Cloud: {e}"
            )

        self.collection_name = COLLECTION_NAME

        # ----------------------------------------------------
        # Create collection if required
        # ----------------------------------------------------

        self.create_collection()

        # ----------------------------------------------------
        # Create payload indexes
        # ----------------------------------------------------

        self.create_payload_indexes()

        print(
            "Vector Store ready!"
        )


    # ========================================================
    # CREATE COLLECTION
    # ========================================================

    def create_collection(self):

        try:

            collections = (
                self.client
                .get_collections()
                .collections
            )

            collection_names = [
                collection.name
                for collection in collections
            ]

            if self.collection_name in collection_names:

                print(
                    f"Collection already exists: "
                    f"{self.collection_name}"
                )

                return

            print(
                f"Creating Qdrant collection: "
                f"{self.collection_name}"
            )

            self.client.create_collection(

                collection_name=self.collection_name,

                vectors_config=VectorParams(

                    size=VECTOR_SIZE,

                    distance=DISTANCE,

                ),

            )

            print(
                "Collection created!"
            )

        except Exception as e:

            # ------------------------------------------------
            # Another process may have created it between
            # checking and creating.
            # ------------------------------------------------

            try:

                collections = (
                    self.client
                    .get_collections()
                    .collections
                )

                collection_names = [
                    collection.name
                    for collection in collections
                ]

                if self.collection_name in collection_names:

                    print(
                        f"Collection already exists: "
                        f"{self.collection_name}"
                    )

                    return

            except Exception:

                pass

            raise RuntimeError(
                f"Could not create Qdrant collection: {e}"
            )


    # ========================================================
    # PAYLOAD INDEXES
    # ========================================================

    def create_payload_indexes(self):

        print(
            "\nChecking Qdrant payload indexes..."
        )

        fields = [

            "candidate_id",

            "candidate_name",

            "filename",

            "document_id",

            "document_name",

            "page_number",

        ]

        for field_name in fields:

            try:

                self.client.create_payload_index(

                    collection_name=self.collection_name,

                    field_name=field_name,

                    field_schema=PayloadSchemaType.KEYWORD,

                    wait=True,

                )

                print(
                    f"✓ Payload index ready: "
                    f"{field_name}"
                )

            except Exception as e:

                error_text = str(e).lower()

                if (

                    "already exists"
                    in error_text

                    or

                    "index exists"
                    in error_text

                ):

                    print(
                        f"✓ Payload index already exists: "
                        f"{field_name}"
                    )

                else:

                    print(
                        f"Warning: Could not create index "
                        f"'{field_name}': {e}"
                    )


    # ========================================================
    # ADD VECTORS
    # ========================================================

    def add_vectors(
        self,
        vectors,
        payloads,
        ids=None,
    ):

        if vectors is None:

            return 0

        if len(vectors) == 0:

            return 0

        if payloads is None:

            raise ValueError(
                "payloads cannot be None."
            )

        if len(vectors) != len(payloads):

            raise ValueError(
                "vectors and payloads must have "
                "the same length."
            )

        # ----------------------------------------------------
        # Generate IDs
        # ----------------------------------------------------

        if ids is None:

            ids = [

                str(uuid.uuid4())

                for _ in vectors

            ]

        if len(ids) != len(vectors):

            raise ValueError(
                "ids and vectors must have "
                "the same length."
            )

        points = []

        for vector, payload, point_id in zip(
            vectors,
            payloads,
            ids
        ):

            # ------------------------------------------------
            # Convert NumPy/list-like vector to normal list.
            #
            # IMPORTANT:
            # Never use:
            #
            #     if not vector
            #
            # on NumPy arrays.
            #
            # That causes:
            #
            # ValueError:
            # The truth value of an array with more than
            # one element is ambiguous.
            # ------------------------------------------------

            vector = list(vector)

            # ------------------------------------------------
            # Validate vector dimension
            # ------------------------------------------------

            if len(vector) != VECTOR_SIZE:

                raise ValueError(

                    f"Invalid vector dimension: "
                    f"{len(vector)}. "

                    f"Expected {VECTOR_SIZE}."

                )

            # ------------------------------------------------
            # Ensure payload is dictionary
            # ------------------------------------------------

            if payload is None:

                payload = {}

            if not isinstance(payload, dict):

                payload = dict(payload)

            else:

                payload = dict(payload)

            # ------------------------------------------------
            # Flatten metadata
            # ------------------------------------------------

            metadata = payload.get(
                "metadata",
                {}
            )

            if isinstance(metadata, dict):

                source = (

                    metadata.get("source")

                    or

                    metadata.get("filename")

                    or

                    metadata.get("document_name")

                )

                page = (

                    metadata.get("page")

                    or

                    metadata.get("page_number")

                )

                if (

                    source

                    and

                    not payload.get("document_name")

                ):

                    payload["document_name"] = str(
                        source
                    )

                if (

                    source

                    and

                    not payload.get("filename")

                ):

                    payload["filename"] = str(
                        source
                    )

                if (

                    page is not None

                    and

                    not payload.get("page_number")

                ):

                    payload["page_number"] = page

            # ------------------------------------------------
            # Normalize candidate metadata
            # ------------------------------------------------

            if payload.get("candidate_id") is not None:

                payload["candidate_id"] = str(
                    payload["candidate_id"]
                )

            if payload.get("candidate_name") is not None:

                payload["candidate_name"] = str(
                    payload["candidate_name"]
                )

            if payload.get("filename") is not None:

                payload["filename"] = str(
                    payload["filename"]
                )

            if payload.get("document_id") is not None:

                payload["document_id"] = str(
                    payload["document_id"]
                )

            if payload.get("document_name") is not None:

                payload["document_name"] = str(
                    payload["document_name"]
                )

            points.append(

                PointStruct(

                    id=point_id,

                    vector=vector,

                    payload=payload,

                )

            )

        print(
            f"Uploading {len(points)} vectors "
            f"to Qdrant Cloud..."
        )

        self.client.upsert(

            collection_name=self.collection_name,

            points=points,

            wait=True,

        )

        print(
            f"Successfully stored "
            f"{len(points)} vectors."
        )

        return len(points)


    # ========================================================
    # SEARCH ALL DOCUMENTS
    # ========================================================

    def search(
        self,
        query_vector,
        limit=5,
    ):

        # ----------------------------------------------------
        # IMPORTANT:
        # query_vector can be a NumPy array.
        #
        # NEVER write:
        #
        #     if not query_vector
        #
        # because NumPy raises:
        #
        # ValueError:
        # The truth value of an array with more than one
        # element is ambiguous.
        # ----------------------------------------------------

        if query_vector is None:

            return []

        try:

            if len(query_vector) == 0:

                return []

        except TypeError:

            return []

        query_vector = list(query_vector)

        # ----------------------------------------------------
        # Validate vector dimension
        # ----------------------------------------------------

        if len(query_vector) != VECTOR_SIZE:

            raise ValueError(

                f"Invalid query vector dimension: "
                f"{len(query_vector)}. "

                f"Expected {VECTOR_SIZE}."

            )

        # ----------------------------------------------------
        # Validate limit
        # ----------------------------------------------------

        try:

            limit = int(limit)

        except Exception:

            limit = 5

        if limit <= 0:

            return []

        # ----------------------------------------------------
        # Qdrant search
        # ----------------------------------------------------

        try:

            response = self.client.query_points(

                collection_name=self.collection_name,

                query=query_vector,

                limit=limit,

                with_payload=True,

                with_vectors=False,

            )

            return response.points

        except Exception as e:

            print(
                f"Qdrant search error: {e}"
            )

            raise


    # ========================================================
    # SEARCH ONE CANDIDATE
    # ========================================================

    def search_candidate(
        self,
        query_vector,
        candidate_id,
        limit=5,
    ):

        # ----------------------------------------------------
        # Safe NumPy handling
        # ----------------------------------------------------

        if query_vector is None:

            return []

        try:

            if len(query_vector) == 0:

                return []

        except TypeError:

            return []

        if candidate_id is None:

            return []

        candidate_id = str(
            candidate_id
        ).strip()

        if not candidate_id:

            return []

        query_vector = list(
            query_vector
        )

        # ----------------------------------------------------
        # Validate vector dimension
        # ----------------------------------------------------

        if len(query_vector) != VECTOR_SIZE:

            raise ValueError(

                f"Invalid query vector dimension: "
                f"{len(query_vector)}. "

                f"Expected {VECTOR_SIZE}."

            )

        # ----------------------------------------------------
        # Validate limit
        # ----------------------------------------------------

        try:

            limit = int(limit)

        except Exception:

            limit = 5

        if limit <= 0:

            return []

        # ----------------------------------------------------
        # Candidate filter
        # ----------------------------------------------------

        candidate_filter = Filter(

            must=[

                FieldCondition(

                    key="candidate_id",

                    match=MatchValue(

                        value=candidate_id

                    ),

                )

            ]

        )

        # ----------------------------------------------------
        # Search Qdrant
        # ----------------------------------------------------

        try:

            print(
                f"Searching Qdrant for candidate: "
                f"{candidate_id}"
            )

            response = self.client.query_points(

                collection_name=self.collection_name,

                query=query_vector,

                query_filter=candidate_filter,

                limit=limit,

                with_payload=True,

                with_vectors=False,

            )

            return response.points

        except Exception as e:

            print(
                f"Qdrant candidate search error: {e}"
            )

            raise


    # ========================================================
    # GET ALL CANDIDATES
    # ========================================================

    def get_candidates(self):

        candidates = {}

        offset = None

        while True:

            records, next_offset = (

                self.client.scroll(

                    collection_name=self.collection_name,

                    scroll_filter=None,

                    limit=100,

                    offset=offset,

                    with_payload=True,

                    with_vectors=False,

                )

            )

            for record in records:

                payload = (

                    record.payload

                    or {}

                )

                if not isinstance(
                    payload,
                    dict
                ):

                    continue

                candidate_id = payload.get(
                    "candidate_id"
                )

                candidate_name = payload.get(
                    "candidate_name"
                )

                if not candidate_id:

                    continue

                if not candidate_name:

                    candidate_name = candidate_id

                candidates[
                    str(candidate_id)
                ] = str(candidate_name)

            if next_offset is None:

                break

            offset = next_offset

        return candidates


    # ========================================================
    # GET CANDIDATE DOCUMENTS
    # ========================================================

    def get_candidate_documents(
        self,
        candidate_id,
    ):

        documents = {}

        if not candidate_id:

            return documents

        candidate_id = str(
            candidate_id
        )

        candidate_filter = Filter(

            must=[

                FieldCondition(

                    key="candidate_id",

                    match=MatchValue(

                        value=candidate_id

                    ),

                )

            ]

        )

        offset = None

        while True:

            records, next_offset = (

                self.client.scroll(

                    collection_name=self.collection_name,

                    scroll_filter=candidate_filter,

                    limit=100,

                    offset=offset,

                    with_payload=True,

                    with_vectors=False,

                )

            )

            for record in records:

                payload = (

                    record.payload

                    or {}

                )

                if not isinstance(
                    payload,
                    dict
                ):

                    continue

                document_id = payload.get(
                    "document_id"
                )

                filename = payload.get(
                    "filename"
                )

                if not document_id:

                    continue

                documents[
                    str(document_id)
                ] = (

                    str(filename)

                    if filename

                    else str(document_id)

                )

            if next_offset is None:

                break

            offset = next_offset

        return documents


    # ========================================================
    # DELETE CANDIDATE
    # ========================================================

    def delete_candidate(
        self,
        candidate_id,
    ):

        if not candidate_id:

            return

        candidate_id = str(
            candidate_id
        )

        print(
            f"Deleting existing vectors for: "
            f"{candidate_id}"
        )

        candidate_filter = Filter(

            must=[

                FieldCondition(

                    key="candidate_id",

                    match=MatchValue(

                        value=candidate_id

                    ),

                )

            ]

        )

        try:

            self.client.delete(

                collection_name=self.collection_name,

                points_selector=candidate_filter,

                wait=True,

            )

            print(
                "✓ Existing candidate vectors "
                "removed (if any)."
            )

        except Exception as e:

            print(
                f"Warning while deleting candidate: "
                f"{e}"
            )


    # ========================================================
    # DELETE DOCUMENT
    # ========================================================

    def delete_document(
        self,
        document_id,
    ):

        if not document_id:

            return

        document_id = str(
            document_id
        )

        document_filter = Filter(

            must=[

                FieldCondition(

                    key="document_id",

                    match=MatchValue(

                        value=document_id

                    ),

                )

            ]

        )

        try:

            self.client.delete(

                collection_name=self.collection_name,

                points_selector=document_filter,

                wait=True,

            )

        except Exception as e:

            print(
                f"Warning while deleting document: "
                f"{e}"
            )


    # ========================================================
    # COLLECTION INFORMATION
    # ========================================================

    def get_collection_info(self):

        try:

            return self.client.get_collection(

                self.collection_name

            )

        except Exception as e:

            print(
                f"Could not get collection info: "
                f"{e}"
            )

            return None


    # ========================================================
    # VECTOR COUNT
    # ========================================================

    def count_vectors(self):

        try:

            result = self.client.count(

                collection_name=self.collection_name,

                exact=True,

            )

            return result.count

        except Exception as e:

            print(
                f"Could not count vectors: "
                f"{e}"
            )

            return 0


    # ========================================================
    # COLLECTION EXISTS
    # ========================================================

    def collection_exists(self):

        try:

            collections = (

                self.client
                .get_collections()
                .collections

            )

            names = [

                collection.name

                for collection in collections

            ]

            return (
                self.collection_name
                in names
            )

        except Exception:

            return False


    # ========================================================
    # CLEAR COLLECTION
    # ========================================================

    def clear_collection(self):

        print(
            f"Deleting collection: "
            f"{self.collection_name}"
        )

        try:

            self.client.delete_collection(

                self.collection_name

            )

            print(
                "Collection deleted."
            )

        except Exception as e:

            print(
                f"Could not delete collection: "
                f"{e}"
            )


    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):

        try:

            self.client.close()

        except Exception:

            pass


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print()

    print(
        "=" * 60
    )

    print(
        "QDRANT VECTOR STORE TEST"
    )

    print(
        "=" * 60
    )

    print(
        f"Project root: {PROJECT_ROOT}"
    )

    print(
        f".env file: {ENV_FILE}"
    )

    print(
        f".env exists: "
        f"{ENV_FILE.exists()}"
    )

    print(
        f"QDRANT_URL loaded: "
        f"{bool(QDRANT_URL)}"
    )

    print(
        f"QDRANT_API_KEY loaded: "
        f"{bool(QDRANT_API_KEY)}"
    )

    store = None

    try:

        store = VectorStore()

        print()

        print(
            "=" * 60
        )

        print(
            "COLLECTION INFORMATION"
        )

        print(
            "=" * 60
        )

        print(
            "Collection:",
            store.collection_name
        )

        print(
            "Vectors:",
            store.count_vectors()
        )

        print(
            "\nCandidates:"
        )

        candidates = (
            store.get_candidates()
        )

        if candidates:

            for (
                candidate_id,
                candidate_name
            ) in candidates.items():

                print(
                    f"  {candidate_name} "
                    f"({candidate_id})"
                )

        else:

            print(
                "  No candidates indexed."
            )

        print()

        print(
            "=" * 60
        )

        print(
            "VECTOR STORE TEST COMPLETE"
        )

        print(
            "=" * 60
        )

    finally:

        if store:

            store.close()