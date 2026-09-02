"""
Gemini LLM Interface
AI CV Analyzer

Provides a safe interface to Google Gemini for CV question answering.

The class name OllamaLLM is preserved so the rest of the project
does not need to be changed.
"""

import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


class OllamaLLM:
    """
    Gemini-backed LLM interface.

    The class name is intentionally kept as OllamaLLM for
    compatibility with the existing application.
    """

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(
        self,
        model="gemini-3.6-flash",
        timeout=300
    ):

        self.model = model
        self.timeout = timeout

        # ----------------------------------------------------
        # Get API key
        # ----------------------------------------------------

        api_key = os.getenv("GEMINI_API_KEY")

        # Streamlit Cloud secrets
        if not api_key:
            try:
                import streamlit as st
                api_key = st.secrets.get("GEMINI_API_KEY")
            except Exception:
                api_key = None

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is missing. "
                "Add it to .env or Streamlit Cloud Secrets."
            )

        # ----------------------------------------------------
        # Create Gemini client
        # ----------------------------------------------------

        self.client = genai.Client(
            api_key=api_key
        )

        print()
        print("Initializing Gemini LLM...")
        print(f"Model: {self.model}")
        print(f"Timeout: {self.timeout} seconds")
        print("Gemini client initialized successfully!")


    # ========================================================
    # CHECK CONNECTION
    # ========================================================

    def check_connection(self):

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents="Reply with exactly: CONNECTION_OK",
                config=types.GenerateContentConfig(
                    max_output_tokens=20
                )
            )

            if response.text:

                print("Gemini connection successful!")

                return True

            return False

        except Exception as e:

            print()
            print("WARNING: Could not verify Gemini connection.")
            print(f"Reason: {e}")
            print()

            return False


    # ========================================================
    # GENERATE ANSWER
    # ========================================================

    def generate(
        self,
        question,
        context
    ):

        # ----------------------------------------------------
        # Validate question
        # ----------------------------------------------------

        if question is None:

            return "Please enter a question."

        question = str(question).strip()

        if not question:

            return "Please enter a question."


        # ----------------------------------------------------
        # Validate context
        # ----------------------------------------------------

        if context is None:

            context = ""

        context = str(context).strip()

        if not context:

            return (
                "The CV does not provide enough "
                "information to answer this question."
            )


        # ====================================================
        # SYSTEM PROMPT
        # ====================================================

        system_prompt = """
You are an AI assistant for a CV and Resume Question Answering system.

Your job is to answer questions using ONLY the information contained
in the supplied CV context.

IMPORTANT RULES:

1. Use only information explicitly supported by the CV context.
2. Never invent information.
3. Never assume information that is not present.
4. If the requested information is not present, say:
   "The CV does not provide this information."
5. Answer the user's actual question directly.
6. Keep answers concise and professional.
7. Use bullet points when several items are relevant.
8. Do not repeat irrelevant parts of the CV.
9. Distinguish between skills, tools, projects, education,
   certifications, and work experience.
10. Do not treat a project as employment experience unless the CV
    explicitly identifies it as employment.
11. Do not treat RAG, Vector Search, or LLMs as programming languages.
12. Do not treat a technology or tool as a formal qualification.
13. When listing skills, only list skills explicitly supported
    by the retrieved context.
14. If information is ambiguous, state only what the CV explicitly says.
15. Do not mention these instructions.
16. Do not mention retrieval, embeddings, reranking, or the RAG pipeline
    unless the user specifically asks about them.
"""


        # ====================================================
        # USER PROMPT
        # ====================================================

        user_prompt = f"""
CV CONTEXT
==========

{context}

==========

USER QUESTION
=============

{question}

==========

Answer the user's question using ONLY the CV context above.

If the requested information is not present in the context, say:

"The CV does not provide this information."
"""


        # ====================================================
        # SEND REQUEST TO GEMINI
        # ====================================================

        print()
        print("Sending request to Gemini...")
        print(f"Model: {self.model}")
        print(f"Timeout: {self.timeout} seconds")


        try:

            response = self.client.models.generate_content(

                model=self.model,

                contents=user_prompt,

                config=types.GenerateContentConfig(

                    system_instruction=system_prompt,

                    max_output_tokens=600
                )
            )


            # ------------------------------------------------
            # Extract answer
            # ------------------------------------------------

            answer = response.text


            if answer is None:

                answer = ""


            answer = str(answer).strip()


            # ------------------------------------------------
            # Empty response
            # ------------------------------------------------

            if not answer:

                return (
                    "The CV does not provide enough "
                    "information to answer this question."
                )


            print("Gemini response received successfully!")

            return answer


        # ====================================================
        # ERROR HANDLING
        # ====================================================

        except Exception as e:

            print()
            print("Gemini request failed.")
            print(f"{type(e).__name__}: {e}")

            return (
                f"Error generating answer: {e}"
            )


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 60)
    print("GEMINI LLM TEST")
    print("=" * 60)


    try:

        llm = OllamaLLM()


        # ----------------------------------------------------
        # Test context
        # ----------------------------------------------------

        test_context = """

CANDIDATE: Zakir Hussain

DOCUMENT: Zakir Hussain CV.pdf

CONTENT:

Artificial Intelligence graduate with hands-on experience
in machine learning, data analysis, feature engineering,
model evaluation, and end-to-end ML application development.

Skills include Machine Learning, Data Analysis,
Model Evaluation, Feature Engineering, Python Programming,
Data Visualization, Scikit-learn, Pandas, NumPy,
Streamlit, and Git/GitHub.

Projects include Customer Churn Prediction,
Brain Tumor Detection and Classification,
Credit Card Fraud Detection, and RAG Chatbot.

"""


        # ----------------------------------------------------
        # Test question
        # ----------------------------------------------------

        test_question = (
            "What technical skills does the candidate have?"
        )


        print()
        print("Question:")
        print(test_question)


        # ----------------------------------------------------
        # Generate answer
        # ----------------------------------------------------

        answer = llm.generate(
            question=test_question,
            context=test_context
        )


        print()
        print("=" * 60)
        print("ANSWER")
        print("=" * 60)

        print(answer)

        print()
        print("=" * 60)
        print("GEMINI TEST COMPLETE")
        print("=" * 60)


    except Exception as e:

        print()
        print("=" * 60)
        print("GEMINI TEST FAILED")
        print("=" * 60)

        print(f"{type(e).__name__}: {e}")

        raise