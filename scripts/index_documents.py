import sys
import os
import shutil
from typing import Optional


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ============================================================
# PROJECT IMPORTS
# ============================================================

from app.ingestion.pdf_loader import load_documents
from app.ingestion.text_chunker import chunk_documents

from app.retrieval.embedding import EmbeddingModel
from app.retrieval.vector_store import VectorStore


# ============================================================
# INDEX A DIRECTORY
# ============================================================

def index_documents(
    data_path: str = "data/raw",
    verbose: bool = True
):
    """
    Index all PDF documents inside a directory.

    This function is used by the original command-line
    indexing pipeline.
    """

    if verbose:

        print("\n==============================")
        print("Initializing indexing pipeline")
        print("==============================\n")

        print(
            f"Document directory: {data_path}"
        )


    # --------------------------------------------------------
    # CHECK DIRECTORY
    # --------------------------------------------------------

    if not os.path.exists(data_path):

        raise FileNotFoundError(
            f"Directory does not exist: {data_path}"
        )


    # --------------------------------------------------------
    # EMBEDDING MODEL
    # --------------------------------------------------------

    if verbose:
        print("\nLoading embedding model...")


    embedding_model = EmbeddingModel()


    # --------------------------------------------------------
    # VECTOR STORE
    # --------------------------------------------------------

    if verbose:
        print("Initializing vector store...")


    vector_store = VectorStore()


    try:

        # ====================================================
        # LOAD DOCUMENTS
        # ====================================================

        if verbose:
            print("\nLoading documents...")


        documents = load_documents(
            data_path
        )


        if verbose:

            print(
                f"Loaded {len(documents)} pages"
            )


        if not documents:

            raise ValueError(
                "No documents found."
            )


        # ====================================================
        # CHUNK DOCUMENTS
        # ====================================================

        if verbose:
            print("\nCreating chunks...")


        chunks = chunk_documents(
            documents
        )


        if verbose:

            print(
                f"Created {len(chunks)} chunks"
            )


        # ====================================================
        # VALIDATE CHUNKS
        # ====================================================

        valid_chunks = []


        for chunk in chunks:

            if not isinstance(
                chunk,
                dict
            ):
                continue


            text = chunk.get(
                "text",
                ""
            )


            if not isinstance(
                text,
                str
            ):
                continue


            if not text.strip():
                continue


            valid_chunks.append(
                chunk
            )


        chunks = valid_chunks


        if verbose:

            print(
                f"Valid chunks: {len(chunks)}"
            )


        if not chunks:

            raise ValueError(
                "No valid chunks were created."
            )


        # ====================================================
        # TEXTS
        # ====================================================

        texts = [

            chunk["text"]

            for chunk in chunks

        ]


        # ====================================================
        # EMBEDDINGS
        # ====================================================

        if verbose:
            print("\nCreating embeddings...")


        vectors = (
            embedding_model.create_embeddings(
                texts
            )
        )


        if verbose:

            print(
                "Embeddings created successfully"
            )


        # ====================================================
        # PAYLOAD
        # ====================================================

        documents_payload = []


        for chunk in chunks:

            metadata = chunk.get(
                "metadata",
                {}
            )


            if isinstance(
                metadata,
                dict
            ):

                metadata = metadata.copy()

            else:

                metadata = {}


            documents_payload.append(

                {

                    "text":
                        chunk["text"],

                    "metadata":
                        metadata

                }

            )


        if verbose:

            print(
                f"\nPrepared "
                f"{len(documents_payload)} records"
            )


        # ====================================================
        # SAVE
        # ====================================================

        if verbose:
            print("\nSaving vectors...")


        vector_store.add_vectors(

            vectors,

            documents_payload

        )


        if verbose:

            print(
                "\n=============================="
            )

            print(
                "Documents stored successfully!"
            )

            print(
                "Pipeline completed successfully!"
            )

            print(
                "=============================="
            )


        return {

            "success": True,

            "documents":
                len(documents),

            "chunks":
                len(chunks),

            "vectors":
                len(vectors),

            "data_path":
                data_path

        }


    finally:

        try:

            vector_store.close()

        except Exception:

            pass


# ============================================================
# INDEX ONE PDF
# ============================================================

def index_single_document(
    pdf_path: str,
    verbose: bool = True
):
    """
    Index one PDF document.

    This function is intended for the Streamlit
    upload interface.
    """

    # --------------------------------------------------------
    # VALIDATE FILE
    # --------------------------------------------------------

    if not pdf_path:

        raise ValueError(
            "No PDF path was provided."
        )


    if not os.path.exists(
        pdf_path
    ):

        raise FileNotFoundError(
            f"PDF not found: {pdf_path}"
        )


    if not pdf_path.lower().endswith(
        ".pdf"
    ):

        raise ValueError(
            "Only PDF files are supported."
        )


    # --------------------------------------------------------
    # CREATE TEMP DIRECTORY
    # --------------------------------------------------------

    temp_dir = os.path.join(

        PROJECT_ROOT,

        "data",

        "_streamlit_upload"

    )


    os.makedirs(
        temp_dir,
        exist_ok=True
    )


    # --------------------------------------------------------
    # COPY PDF
    # --------------------------------------------------------

    filename = os.path.basename(
        pdf_path
    )


    destination = os.path.join(
        temp_dir,
        filename
    )


    shutil.copy2(
        pdf_path,
        destination
    )


    if verbose:

        print("\n==============================")
        print("Indexing uploaded CV")
        print("==============================")

        print(
            f"PDF: {filename}"
        )


    # --------------------------------------------------------
    # USE SAME PIPELINE
    # --------------------------------------------------------

    result = index_documents(

        data_path=temp_dir,

        verbose=verbose

    )


    # --------------------------------------------------------
    # ADD UPLOAD INFORMATION
    # --------------------------------------------------------

    result["filename"] = filename

    result["pdf_path"] = pdf_path


    return result


# ============================================================
# MAIN
# ============================================================

def main():

    """
    Original command-line entry point.

    Run:

        python scripts/index_documents.py
    """

    result = index_documents(
        data_path="data/raw",
        verbose=True
    )


    print(
        "\nIndexing result:"
    )

    print(
        result
    )


# ============================================================
# RUN ONLY WHEN EXECUTED DIRECTLY
# ============================================================

if __name__ == "__main__":

    main()