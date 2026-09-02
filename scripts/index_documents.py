# ============================================================
# INDEX DOCUMENTS
# AI CV ANALYZER
# PDF -> PAGE-AWARE CHUNKS -> EMBEDDINGS -> QDRANT CLOUD
# ============================================================

from pathlib import Path
import os
import re
import sys
import uuid
from typing import List, Dict, Any


from dotenv import load_dotenv
from pypdf import PdfReader


from qdrant_client import QdrantClient, models
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
)


from sentence_transformers import SentenceTransformer


# ============================================================
# ENVIRONMENT
# ============================================================

PROJECT_ROOT = Path(
    __file__
).resolve().parent.parent


ENV_FILE = PROJECT_ROOT / ".env"


load_dotenv(
    dotenv_path=ENV_FILE,
    override=True
)


# ============================================================
# PROJECT PATHS
# ============================================================

DATA_DIR = PROJECT_ROOT / "data"


# ============================================================
# QDRANT CONFIGURATION
# ============================================================

QDRANT_URL = os.getenv(
    "QDRANT_URL"
)


QDRANT_API_KEY = os.getenv(
    "QDRANT_API_KEY"
)


COLLECTION_NAME = (
    "cv_documents"
)


# ============================================================
# EMBEDDING CONFIGURATION
# ============================================================

EMBEDDING_MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)


VECTOR_SIZE = 384


# ============================================================
# CHUNKING
# ============================================================

CHUNK_SIZE = 1200

CHUNK_OVERLAP = 200


# ============================================================
# VALIDATE ENVIRONMENT
# ============================================================

if not QDRANT_URL:

    raise ValueError(

        "QDRANT_URL is missing from .env"

    )


if not QDRANT_API_KEY:

    raise ValueError(

        "QDRANT_API_KEY is missing from .env"

    )


# ============================================================
# GLOBAL MODELS
# ============================================================

_embedding_model = None

_qdrant_client = None


# ============================================================
# EMBEDDING MODEL
# ============================================================

def get_embedding_model():

    global _embedding_model


    if _embedding_model is None:

        print()

        print(
            "Loading embedding model..."
        )

        print(

            f"Model: "
            f"{EMBEDDING_MODEL_NAME}"

        )


        _embedding_model = (
            SentenceTransformer(
                EMBEDDING_MODEL_NAME
            )
        )


        print(
            "Embedding model loaded successfully!"
        )


    return _embedding_model


# ============================================================
# QDRANT CLIENT
# ============================================================

def get_qdrant_client():

    global _qdrant_client


    if _qdrant_client is None:

        print()

        print(
            "Initializing Qdrant Cloud Vector Store..."
        )

        print(

            "Connecting to Qdrant Cloud: "
            f"{QDRANT_URL}"

        )


        _qdrant_client = QdrantClient(

            url=QDRANT_URL,

            api_key=QDRANT_API_KEY,

            timeout=60,

        )


        try:

            _qdrant_client.get_collections()


            print(
                "Qdrant Cloud connection successful!"
            )


        except Exception as e:

            print(
                "Qdrant Cloud connection failed!"
            )

            print(
                str(e)
            )

            raise


    return _qdrant_client


# ============================================================
# ENSURE COLLECTION
# ============================================================

def ensure_collection():

    client = get_qdrant_client()


    collections = (
        client.get_collections()
    )


    collection_names = [

        collection.name

        for collection
        in collections.collections

    ]


    if COLLECTION_NAME in collection_names:

        print(

            f"Collection already exists: "
            f"{COLLECTION_NAME}"

        )

        return


    print(

        f"Creating Qdrant collection: "
        f"{COLLECTION_NAME}"

    )


    client.create_collection(

        collection_name=COLLECTION_NAME,

        vectors_config=VectorParams(

            size=VECTOR_SIZE,

            distance=Distance.COSINE,

        ),

    )


    print(
        "Collection created!"
    )


# ============================================================
# ENSURE PAYLOAD INDEXES
# ============================================================

def ensure_payload_indexes():

    """
    Creates the Qdrant payload indexes required for
    candidate-specific searching and document filtering.
    """

    client = get_qdrant_client()


    print()

    print(
        "Checking Qdrant payload indexes..."
    )


    fields = [

        "candidate_id",

        "candidate_name",

        "filename",

        "document_id",

        "document_name",

    ]


    for field_name in fields:

        try:

            client.create_payload_index(

                collection_name=COLLECTION_NAME,

                field_name=field_name,

                field_schema=(
                    models.PayloadSchemaType.KEYWORD
                ),

                wait=True,

            )


            print(

                f"✓ Payload index ready: "
                f"{field_name}"

            )


        except Exception as e:

            error = str(
                e
            ).lower()


            if (

                "already exists"
                in error

                or

                "already exist"
                in error

                or

                "duplicate"
                in error

                or

                "conflict"
                in error

            ):

                print(

                    f"✓ Payload index already exists: "
                    f"{field_name}"

                )


            else:

                print(

                    f"Warning: Could not create "
                    f"index '{field_name}': {e}"

                )


# ============================================================
# CANDIDATE ID
# ============================================================

def create_candidate_id(
    filename: str,
) -> str:

    """
    Example:

        Zakir Hussain CV.pdf

    becomes:

        zakir_hussain_cv
    """

    if not filename:

        return (
            "unknown_candidate"
        )


    name = str(
        filename
    )


    name = re.sub(

        r"\.pdf$",

        "",

        name,

        flags=re.IGNORECASE,

    )


    name = name.lower()


    name = re.sub(

        r"[^a-z0-9]+",

        "_",

        name,

    )


    name = re.sub(

        r"_+",

        "_",

        name,

    )


    name = name.strip(
        "_"
    )


    if not name:

        return (
            "unknown_candidate"
        )


    return name


# ============================================================
# CANDIDATE NAME
# ============================================================

def extract_candidate_name(
    filename: str,
) -> str:

    name = Path(
        filename
    ).stem


    name = re.sub(

        r"\b(cv|resume|curriculum\s+vitae)\b",

        "",

        name,

        flags=re.IGNORECASE,

    )


    name = re.sub(

        r"[_\-]+",

        " ",

        name,

    )


    name = re.sub(

        r"\s+",

        " ",

        name,

    ).strip()


    if not name:

        name = Path(
            filename
        ).stem


    return name


# ============================================================
# NORMALIZE TEXT
# ============================================================

def normalize_text(
    text: str,
) -> str:

    if text is None:

        return ""


    text = str(
        text
    )


    text = text.replace(
        "\x00",
        " ",
    )


    text = re.sub(

        r"[ \t]+",

        " ",

        text,

    )


    text = re.sub(

        r"\n{3,}",

        "\n\n",

        text,

    )


    return text.strip()


# ============================================================
# READ PDF PAGES
# ============================================================

def read_pdf_pages(
    pdf_path: str | Path,
) -> List[Dict[str, Any]]:

    """
    Read a PDF while PRESERVING page numbers.

    Returns:

        [
            {
                "page_number": 1,
                "text": "..."
            },
            {
                "page_number": 2,
                "text": "..."
            }
        ]

    This is the key change that allows Qdrant sources
    to report the correct page number.
    """

    pdf_path = Path(
        pdf_path
    )


    if not pdf_path.exists():

        raise FileNotFoundError(

            f"PDF not found: {pdf_path}"

        )


    if not pdf_path.is_file():

        raise ValueError(

            f"Path is not a file: {pdf_path}"

        )


    if pdf_path.suffix.lower() != ".pdf":

        raise ValueError(

            "Only PDF files are supported."

        )


    print(

        f"Reading: {pdf_path.name}"

    )


    reader = PdfReader(
        str(pdf_path)
    )


    pages = []


    total_characters = 0


    for page_number, page in enumerate(

        reader.pages,

        start=1,

    ):

        try:

            text = page.extract_text()


        except Exception as e:

            print(

                f"Warning: Could not extract "
                f"page {page_number}: {e}"

            )

            text = ""


        if text is None:

            text = ""


        text = str(
            text
        )


        text = text.replace(

            "\x00",

            " ",

        )


        text = re.sub(

            r"[ \t]+",

            " ",

            text,

        )


        text = re.sub(

            r"\n{3,}",

            "\n\n",

            text,

        )


        text = text.strip()


        if text:

            pages.append({

                "page_number":
                    page_number,

                "text":
                    text,

            })


            total_characters += len(
                text
            )


    if not pages:

        raise ValueError(

            "No readable text was extracted "
            "from the PDF."

        )


    print()

    print(

        f"Extracted approximately "
        f"{total_characters:,} characters "
        f"from {len(reader.pages)} PDF pages."

    )


    print(

        f"Readable pages: "
        f"{len(pages)}"

    )


    return pages


# ============================================================
# BACKWARD-COMPATIBLE READ PDF
# ============================================================

def read_pdf(
    pdf_path: str | Path,
) -> str:

    """
    Backward-compatible helper.

    Returns the complete PDF text.

    The indexing pipeline itself uses read_pdf_pages()
    so that page metadata is preserved.
    """

    pages = read_pdf_pages(
        pdf_path
    )


    return "\n\n".join(

        page["text"]

        for page in pages

    )


# ============================================================
# CHUNK ONE PAGE
# ============================================================

def chunk_page_text(
    text: str,
    page_number: int,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> List[Dict[str, Any]]:

    """
    Split one PDF page into chunks while preserving
    the page number.
    """

    text = normalize_text(
        text
    )


    if not text:

        return []


    if overlap >= chunk_size:

        raise ValueError(

            "Chunk overlap must be smaller "
            "than chunk size."

        )


    chunks = []


    start = 0


    text_length = len(
        text
    )


    chunk_index = 0


    while start < text_length:

        end = min(

            start + chunk_size,

            text_length,

        )


        chunk = text[
            start:end
        ].strip()


        if chunk:

            chunks.append({

                "text":
                    chunk,

                "page_number":
                    page_number,

                "chunk_index":
                    chunk_index,

            })


            chunk_index += 1


        if end >= text_length:

            break


        next_start = (
            end - overlap
        )


        if next_start <= start:

            next_start = end


        start = next_start


    return chunks


# ============================================================
# CREATE PAGE-AWARE CHUNKS
# ============================================================

def create_page_aware_chunks(
    pages: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:

    """
    Create chunks from each page separately.

    This prevents a chunk from losing its original PDF
    page number.
    """

    all_chunks = []


    global_chunk_index = 0


    for page in pages:

        page_number = page.get(
            "page_number"
        )


        page_text = page.get(
            "text",
            ""
        )


        page_chunks = chunk_page_text(

            text=page_text,

            page_number=page_number,

        )


        for chunk in page_chunks:

            chunk["chunk_index"] = (
                global_chunk_index
            )


            all_chunks.append(
                chunk
            )


            global_chunk_index += 1


    return all_chunks


# ============================================================
# OLD CHUNK TEXT COMPATIBILITY FUNCTION
# ============================================================

def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> List[str]:

    """
    Backward-compatible text chunking helper.

    This function does NOT preserve page information.

    The actual indexing pipeline uses
    create_page_aware_chunks().
    """

    text = normalize_text(
        text
    )


    if not text:

        return []


    if overlap >= chunk_size:

        raise ValueError(

            "Chunk overlap must be smaller "
            "than chunk size."

        )


    chunks = []


    start = 0


    text_length = len(
        text
    )


    while start < text_length:

        end = min(

            start + chunk_size,

            text_length,

        )


        chunk = text[
            start:end
        ].strip()


        if chunk:

            chunks.append(
                chunk
            )


        if end >= text_length:

            break


        next_start = (
            end - overlap
        )


        if next_start <= start:

            next_start = end


        start = next_start


    return chunks


# ============================================================
# CREATE EMBEDDINGS
# ============================================================

def create_embeddings(
    texts: List[str],
) -> List[List[float]]:

    if not texts:

        return []


    model = get_embedding_model()


    print()


    print(

        f"Creating embeddings for "
        f"{len(texts)} chunks..."

    )


    embeddings = model.encode(

        texts,

        batch_size=32,

        show_progress_bar=True,

        normalize_embeddings=True,

        convert_to_numpy=True,

    )


    vectors = []


    for embedding in embeddings:

        vector = embedding.tolist()


        vectors.append(
            vector
        )


    for index, vector in enumerate(
        vectors
    ):

        if len(vector) != VECTOR_SIZE:

            raise ValueError(

                f"Embedding dimension mismatch "
                f"at index {index}. "

                f"Expected {VECTOR_SIZE}, "

                f"got {len(vector)}."

            )


    print()


    print(

        f"Created {len(vectors)} "
        f"{VECTOR_SIZE}-dimensional vectors."

    )


    return vectors


# ============================================================
# DELETE EXISTING CANDIDATE
# ============================================================

def delete_existing_candidate(
    candidate_id: str,
):

    client = get_qdrant_client()


    print()


    print(

        f"Checking existing vectors for: "
        f"{candidate_id}"

    )


    candidate_filter = models.Filter(

        must=[

            models.FieldCondition(

                key="candidate_id",

                match=models.MatchValue(

                    value=candidate_id

                ),

            )

        ]

    )


    try:

        client.delete(

            collection_name=COLLECTION_NAME,

            points_selector=(

                models.FilterSelector(

                    filter=candidate_filter

                )

            ),

            wait=True,

        )


        print(

            "✓ Existing candidate vectors removed "
            "(if any)."

        )


    except Exception as e:

        print(

            f"Warning: Could not delete "
            f"existing vectors: {e}"

        )


# ============================================================
# STORE VECTORS
# ============================================================

def store_vectors(
    vectors: List[List[float]],
    chunks: List[Dict[str, Any]],
    candidate_id: str,
    candidate_name: str,
    filename: str,
) -> int:

    """
    Store page-aware chunks in Qdrant.

    Every vector receives:

        candidate_id
        candidate_name
        filename
        document_id
        document_name
        page_number
        chunk_id
        text
        source
    """

    if len(vectors) != len(chunks):

        raise ValueError(

            "Number of vectors does not match "
            "number of chunks."

        )


    client = get_qdrant_client()


    points = []


    # --------------------------------------------------------
    # One document ID for the entire PDF
    # --------------------------------------------------------

    document_id = str(
        uuid.uuid4()
    )


    for chunk_index, (

        vector,

        chunk_data,

    ) in enumerate(

        zip(

            vectors,

            chunks,

        )

    ):

        point_id = str(
            uuid.uuid4()
        )


        # ----------------------------------------------------
        # Chunk data
        # ----------------------------------------------------

        if isinstance(
            chunk_data,
            dict
        ):

            chunk_text_value = (
                chunk_data.get(
                    "text",
                    ""
                )
            )

            page_number = (
                chunk_data.get(
                    "page_number"
                )
            )

            original_chunk_index = (
                chunk_data.get(
                    "chunk_index",
                    chunk_index
                )
            )

        else:

            # ------------------------------------------------
            # Compatibility fallback
            # ------------------------------------------------

            chunk_text_value = str(
                chunk_data
            )

            page_number = None

            original_chunk_index = (
                chunk_index
            )


        if not isinstance(
            chunk_text_value,
            str
        ):

            chunk_text_value = str(
                chunk_text_value
            )


        chunk_text_value = (
            chunk_text_value.strip()
        )


        # ----------------------------------------------------
        # IMPORTANT:
        # Store page number as a string because Qdrant's
        # existing payload indexes use keyword fields.
        # ----------------------------------------------------

        if page_number is not None:

            page_number_value = str(
                page_number
            )

        else:

            page_number_value = None


        # ----------------------------------------------------
        # Payload
        # ----------------------------------------------------

        payload = {

            "candidate_id":
                str(candidate_id),

            "candidate_name":
                str(candidate_name),

            "filename":
                str(filename),

            "document_id":
                str(document_id),

            "document_name":
                str(filename),

            "chunk_id":
                int(original_chunk_index),

            "text":
                chunk_text_value,

            "source":
                str(filename),

        }


        # ----------------------------------------------------
        # Add page number only when available
        # ----------------------------------------------------

        if page_number_value is not None:

            payload[
                "page_number"
            ] = page_number_value


        # ----------------------------------------------------
        # Create point
        # ----------------------------------------------------

        points.append(

            PointStruct(

                id=point_id,

                vector=list(vector),

                payload=payload,

            )

        )


    print()


    print(

        f"Uploading {len(points)} vectors "
        f"to Qdrant Cloud..."

    )


    client.upsert(

        collection_name=COLLECTION_NAME,

        points=points,

        wait=True,

    )


    print()


    print(

        f"Successfully stored "
        f"{len(points)} vectors."

    )


    return len(points)


# ============================================================
# INDEX ONE DOCUMENT
# ============================================================

def index_single_document(
    pdf_path: str | Path,
    verbose: bool = True,
) -> Dict[str, Any]:

    """
    Index a single CV.

    Page numbers are preserved in every Qdrant payload.
    """

    pdf_path = Path(
        pdf_path
    )


    if not str(
        pdf_path
    ).strip():

        raise ValueError(

            "No PDF path was provided."

        )


    if not pdf_path.exists():

        raise FileNotFoundError(

            f"PDF not found: {pdf_path}"

        )


    if not pdf_path.is_file():

        raise ValueError(

            f"Path is not a file: {pdf_path}"

        )


    if pdf_path.suffix.lower() != ".pdf":

        raise ValueError(

            "Only PDF files are supported."

        )


    filename = pdf_path.name


    candidate_name = (
        extract_candidate_name(
            filename
        )
    )


    candidate_id = (
        create_candidate_id(
            filename
        )
    )


    if verbose:

        print()

        print(
            "============================================"
        )

        print(
            "INDEXING DOCUMENT"
        )

        print(
            "============================================"
        )

        print(
            f"Filename:       {filename}"
        )

        print(
            f"Candidate name: {candidate_name}"
        )

        print(
            f"Candidate ID:   {candidate_id}"
        )

        print(
            "============================================"
        )


    # ========================================================
    # QDRANT
    # ========================================================

    ensure_collection()

    ensure_payload_indexes()


    # ========================================================
    # PDF
    # ========================================================

    pages = read_pdf_pages(
        pdf_path
    )


    # ========================================================
    # PAGE-AWARE CHUNKS
    # ========================================================

    chunks = (
        create_page_aware_chunks(
            pages
        )
    )


    if not chunks:

        raise ValueError(

            "No text chunks were created "
            "from the PDF."

        )


    if verbose:

        print()

        print(

            f"Created {len(chunks)} "
            f"page-aware text chunks."

        )


        # ----------------------------------------------------
        # Show page distribution
        # ----------------------------------------------------

        page_numbers = [

            chunk.get(
                "page_number"
            )

            for chunk in chunks

        ]


        unique_pages = sorted({

            page

            for page in page_numbers

            if page is not None

        })


        print(

            f"Chunks cover PDF pages: "
            f"{unique_pages}"

        )


    # ========================================================
    # REMOVE OLD CV
    # ========================================================

    delete_existing_candidate(
        candidate_id
    )


    # ========================================================
    # EMBEDDINGS
    # ========================================================

    texts = [

        chunk["text"]

        for chunk in chunks

    ]


    vectors = create_embeddings(
        texts
    )


    # ========================================================
    # QDRANT
    # ========================================================

    stored_count = store_vectors(

        vectors=vectors,

        chunks=chunks,

        candidate_id=candidate_id,

        candidate_name=candidate_name,

        filename=filename,

    )


    # ========================================================
    # RESULT
    # ========================================================

    result = {

        "success":
            True,

        "filename":
            filename,

        "candidate_name":
            candidate_name,

        "candidate_id":
            candidate_id,

        "pages":
            len(pages),

        "chunks":
            len(chunks),

        "vectors":
            stored_count,

        "vector_dimension":
            VECTOR_SIZE,

    }


    if verbose:

        print()

        print(
            "============================================"
        )

        print(
            "INDEXING COMPLETE"
        )

        print(
            "============================================"
        )

        print(
            f"Candidate: {candidate_name}"
        )

        print(
            f"Candidate ID: {candidate_id}"
        )

        print(
            f"PDF pages: {len(pages)}"
        )

        print(
            f"Chunks: {len(chunks)}"
        )

        print(
            f"Vectors: {stored_count}"
        )

        print(
            "Page metadata: ENABLED"
        )

        print(
            "Status: SUCCESS"
        )

        print(
            "============================================"
        )


    return result


# ============================================================
# COMPATIBILITY ALIAS
# ============================================================

def index_document(
    pdf_path: str | Path,
    verbose: bool = True,
):

    return index_single_document(

        pdf_path,

        verbose=verbose,

    )


# ============================================================
# INDEX DIRECTORY
# ============================================================

def index_directory(
    directory: str | Path,
    verbose: bool = True,
) -> List[Dict[str, Any]]:

    directory = Path(
        directory
    )


    if not directory.exists():

        raise FileNotFoundError(

            f"Directory not found: {directory}"

        )


    pdf_files = sorted(

        directory.glob(
            "*.pdf"
        )

    )


    if not pdf_files:

        print()

        print(

            f"No PDF files found in: "
            f"{directory}"

        )

        return []


    results = []


    for pdf_file in pdf_files:

        try:

            result = (
                index_single_document(

                    pdf_file,

                    verbose=verbose,

                )
            )


            results.append(
                result
            )


        except Exception as e:

            print()

            print(
                f"FAILED: {pdf_file.name}"
            )

            print(
                f"Error: {e}"
            )


            results.append({

                "success":
                    False,

                "filename":
                    pdf_file.name,

                "error":
                    str(e),

            })


    return results


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print()

    print(
        "============================================"
    )

    print(
        "AI CV ANALYZER"
    )

    print(
        "PDF INDEXING SYSTEM"
    )

    print(
        "============================================"
    )


    try:

        # ----------------------------------------------------
        # Ensure Qdrant is ready
        # ----------------------------------------------------

        ensure_collection()

        ensure_payload_indexes()


        # ----------------------------------------------------
        # Require PDF argument
        # ----------------------------------------------------

        if len(sys.argv) < 2:

            print()

            print(
                "Usage:"
            )

            print()

            print(

                'python scripts/index_documents.py '
                '"data/raw/Zakir Hussain CV.pdf"'

            )

            print()

            raise SystemExit(0)


        pdf_path = Path(
            sys.argv[1]
        )


        # ----------------------------------------------------
        # Index
        # ----------------------------------------------------

        result = (
            index_single_document(

                pdf_path,

                verbose=True,

            )
        )


        # ----------------------------------------------------
        # Final result
        # ----------------------------------------------------

        print()

        print(
            "Final result:"
        )

        print(
            result
        )


    except KeyboardInterrupt:

        print(
            "\nIndexing cancelled."
        )


    except Exception as e:

        print()

        print(
            "============================================"
        )

        print(
            "INDEXING FAILED"
        )

        print(
            "============================================"
        )

        print(
            str(e)
        )

        print(
            "============================================"
        )

        raise