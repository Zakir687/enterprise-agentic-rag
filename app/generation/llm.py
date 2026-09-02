"""
Ollama LLM Interface
AI CV Analyzer

Provides a safe interface to a locally running Ollama model.
"""

import requests


class OllamaLLM:

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(
        self,
        model="llama3.2:3b",
        host="http://localhost:11434",
        timeout=300
    ):

        self.model = model

        self.host = host.rstrip("/")

        self.timeout = timeout

        print(
            "Initializing Ollama LLM..."
        )

        print(
            f"Model: {self.model}"
        )

        print(
            f"Timeout: {self.timeout} seconds"
        )

        self.check_connection()


    # ========================================================
    # CHECK OLLAMA CONNECTION
    # ========================================================

    def check_connection(self):

        try:

            response = requests.get(

                f"{self.host}/api/tags",

                timeout=10

            )

            response.raise_for_status()

            data = response.json()

            models = data.get(
                "models",
                []
            )

            available_models = [

                model.get(
                    "name",
                    ""
                )

                for model in models

            ]


            # ------------------------------------------------
            # Exact model exists
            # ------------------------------------------------

            if self.model in available_models:

                print(
                    "Ollama connection successful!"
                )

                return


            # ------------------------------------------------
            # Search for similar model
            # ------------------------------------------------

            model_base = (
                self.model.split(":")[0]
            )

            matching_models = [

                model_name

                for model_name
                in available_models

                if model_name.startswith(
                    model_base
                )

            ]


            if matching_models:

                print()

                print(
                    f"WARNING: Exact model "
                    f"'{self.model}' was not found."
                )

                print(
                    "Similar installed model(s):"
                )

                for model_name in matching_models:

                    print(
                        f"  - {model_name}"
                    )

                print()

                print(
                    f"If necessary, run:"
                )

                print(
                    f"ollama pull {self.model}"
                )

                return


            # ------------------------------------------------
            # No matching model
            # ------------------------------------------------

            print()

            print(
                f"WARNING: Model "
                f"'{self.model}' was not found."
            )

            print()

            print(
                "Available models:"
            )

            if available_models:

                for model_name in available_models:

                    print(
                        f"  - {model_name}"
                    )

            else:

                print(
                    "  No models found."
                )

            print()

            print(
                f"Run:"
            )

            print(
                f"ollama pull {self.model}"
            )


        except requests.exceptions.ConnectionError:

            raise RuntimeError(

                "\nCould not connect to Ollama.\n\n"

                "Make sure Ollama is running.\n\n"

                "Test it using:\n"

                "ollama run llama3.2:3b"

            )


        except requests.exceptions.Timeout:

            raise RuntimeError(

                "Ollama connection check timed out."

            )


        except Exception as e:

            raise RuntimeError(

                f"Could not connect to Ollama: {e}"

            )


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

            return (
                "Please enter a question."
            )


        question = str(
            question
        ).strip()


        if not question:

            return (
                "Please enter a question."
            )


        # ----------------------------------------------------
        # Validate context
        # ----------------------------------------------------

        if context is None:

            context = ""


        context = str(
            context
        ).strip()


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
        # OLLAMA REQUEST
        # ====================================================

        payload = {

            "model": self.model,

            "messages": [

                {
                    "role": "system",

                    "content":
                        system_prompt

                },

                {
                    "role": "user",

                    "content":
                        user_prompt

                }

            ],

            "stream": False,

            "options": {

                "temperature": 0.1,

                "top_p": 0.9,

                # Prevent unnecessarily long answers.
                "num_predict": 300

            }

        }


        # ====================================================
        # SEND REQUEST
        # ====================================================

        print()

        print(
            "Sending request to Ollama..."
        )

        print(
            f"Model: {self.model}"
        )

        print(
            f"Timeout: {self.timeout} seconds"
        )


        try:

            response = requests.post(

                f"{self.host}/api/chat",

                json=payload,

                timeout=self.timeout

            )


            response.raise_for_status()


            data = response.json()


            # ------------------------------------------------
            # Extract message
            # ------------------------------------------------

            message = data.get(

                "message",

                {}

            )


            if not isinstance(
                message,
                dict
            ):

                message = {}


            answer = message.get(

                "content",

                ""

            )


            if answer is None:

                answer = ""


            answer = str(
                answer
            ).strip()


            # ------------------------------------------------
            # Empty response
            # ------------------------------------------------

            if not answer:

                return (

                    "The CV does not provide enough "
                    "information to answer this question."

                )


            print(
                "Ollama response received successfully!"
            )


            return answer


        # ====================================================
        # CONNECTION ERROR
        # ====================================================

        except requests.exceptions.ConnectionError:

            return (

                "Error: Could not connect to Ollama. "
                "Please make sure Ollama is running."

            )


        # ====================================================
        # TIMEOUT
        # ====================================================

        except requests.exceptions.Timeout:

            return (

                "Error: Ollama took longer than "
                f"{self.timeout} seconds to generate "
                "the answer."

            )


        # ====================================================
        # HTTP ERROR
        # ====================================================

        except requests.exceptions.HTTPError as e:

            return (

                "Error: Ollama returned an HTTP error: "
                f"{e}"

            )


        # ====================================================
        # GENERAL ERROR
        # ====================================================

        except Exception as e:

            return (

                f"Error generating answer: {e}"

            )


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()

    print(
        "=" * 60
    )

    print(
        "OLLAMA LLM TEST"
    )

    print(
        "=" * 60
    )


    llm = None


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

            "What technical skills "
            "does the candidate have?"

        )


        print()

        print(
            "Question:"
        )

        print(
            test_question
        )


        # ----------------------------------------------------
        # Generate answer
        # ----------------------------------------------------

        answer = llm.generate(

            question=test_question,

            context=test_context

        )


        print()

        print(
            "=" * 60
        )

        print(
            "ANSWER"
        )

        print(
            "=" * 60
        )

        print(
            answer
        )


        print()

        print(
            "=" * 60
        )

        print(
            "OLLAMA TEST COMPLETE"
        )

        print(
            "=" * 60
        )


    except Exception as e:

        print()

        print(
            "=" * 60
        )

        print(
            "OLLAMA TEST FAILED"
        )

        print(
            "=" * 60
        )

        print(
            f"{type(e).__name__}: {e}"
        )

        raise