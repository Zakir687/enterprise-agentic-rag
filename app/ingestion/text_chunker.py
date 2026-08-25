from langchain_text_splitters import RecursiveCharacterTextSplitter



# ==========================================
# Preprocess CV Text
# ==========================================

def preprocess_text(text):


    sections = [

        "PROFESSIONAL SUMMARY",
        "EDUCATION",
        "INTERNSHIP EXPERIENCE",
        "SKILLS",
        "CERTIFICATES"

    ]


    for section in sections:


        text = text.replace(

            section,

            f"\n\n{section}\n\n"

        )


    return text





# ==========================================
# Chunk Documents
# ==========================================

def chunk_documents(documents):


    splitter = RecursiveCharacterTextSplitter(

        chunk_size=350,

        chunk_overlap=50,

        separators=[

            "\n\n",

            "\n",

            "•",

            "-"

        ]

    )



    all_chunks = []



    for document in documents:


        # Your pdf_loader returns dict

        text = document.get(

            "text",

            ""

        )


        if not text:

            continue



        text = preprocess_text(text)



        chunks = splitter.split_text(

            text

        )



        for chunk in chunks:


            all_chunks.append(

                {


                    "text": chunk,


                    "metadata": {


                        "source":

                            document.get(

                                "document_name",

                                "Unknown"

                            ),



                        "page":

                            document.get(

                                "page_number",

                                "Unknown"

                            )

                    }

                }

            )



    return all_chunks
