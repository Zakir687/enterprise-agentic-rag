from pathlib import Path
from pypdf import PdfReader



# ======================================
# Load Single PDF
# ======================================

def load_pdf(file_path):

    file_path = Path(file_path)

    reader = PdfReader(file_path)

    documents = []


    for page_number, page in enumerate(reader.pages):

        text = page.extract_text()


        if text:

            documents.append(

                {

                    "document_name": file_path.name,

                    "page_number": page_number + 1,

                    "text": text

                }

            )


    return documents





# ======================================
# Load All PDFs From Folder
# ======================================

def load_documents(folder_path):


    folder = Path(folder_path)


    all_documents = []



    for pdf_file in folder.glob("*.pdf"):


        print(
            f"Reading: {pdf_file.name}"
        )


        documents = load_pdf(pdf_file)


        all_documents.extend(
            documents
        )


    return all_documents





# ======================================
# Test
# ======================================

if __name__ == "__main__":


    docs = load_documents(

        "data/raw"

    )


    print(

        "Total pages extracted:",

        len(docs)

    )


    for doc in docs[:2]:

        print("\n----------------")

        print(doc)