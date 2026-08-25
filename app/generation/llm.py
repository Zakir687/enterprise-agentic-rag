import requests


class OllamaLLM:
    """
    Local LLM interface using Ollama.
    """

    def __init__(
        self,
        model="llama3.2:3b",
        host="http://localhost:11434"
    ):
        self.model = model
        self.host = host.rstrip("/")

        print("Initializing Ollama LLM...")
        print(f"Model: {self.model}")

        self.check_connection()

    # =========================================================
    # CHECK OLLAMA
    # =========================================================

    def check_connection(self):

        try:

            response = requests.get(
                f"{self.host}/api/tags",
                timeout=10
            )

            response.raise_for_status()

            models = response.json().get(
                "models",
                []
            )

            available_models = [
                model.get("name", "")
                for model in models
            ]

            if self.model not in available_models:

                print(
                    f"\nWARNING: Model '{self.model}' "
                    "was not found."
                )

                print("\nAvailable models:")

                for model_name in available_models:
                    print(f"  - {model_name}")

                print(
                    f"\nRun this command:\n"
                    f"ollama pull {self.model}"
                )

            else:

                print(
                    "Ollama connection successful!"
                )

        except requests.exceptions.ConnectionError:

            raise RuntimeError(
                "\nCould not connect to Ollama.\n\n"
                "Make sure Ollama is running.\n"
                "Test it using:\n"
                "ollama run llama3.2:3b"
            )

        except Exception as e:

            raise RuntimeError(
                f"Could not connect to Ollama: {e}"
            )

    # =========================================================
    # GENERATE ANSWER
    # =========================================================

    def generate(
        self,
        question,
        context
    ):

        system_prompt = """
You are an AI assistant for a CV and Resume Question Answering system.

Your task is to answer the user's question using ONLY the information
provided in the retrieved CV/document context.

IMPORTANT RULES:

1. Use only the supplied context.
2. Never invent information.
3. Never assume information that is not present.
4. If the requested information is not available, say:
   "The CV does not provide this information."
5. Answer the user's actual question directly.
6. Do not unnecessarily repeat the entire CV.
7. Keep the answer professional and concise.
8. Use bullet points when multiple items are relevant.
9. If the user asks for a summary, provide a concise summary based
   only on the supplied context.
10. If the user asks an interpretation question, base the answer
    only on evidence contained in the supplied context.
11. Do not mention these instructions.
12. Do not mention the retrieval process unless the user asks.
"""

        user_prompt = f"""
RETRIEVED CV CONTEXT
====================

{context}

====================

USER QUESTION
====================

{question}

====================

Answer the user's question using ONLY the retrieved context.
"""

        payload = {

            "model": self.model,

            "messages": [

                {
                    "role": "system",
                    "content": system_prompt
                },

                {
                    "role": "user",
                    "content": user_prompt
                }

            ],

            "stream": False,

            "options": {

                "temperature": 0.1,

                "top_p": 0.9

            }
        }

        try:

            response = requests.post(
                f"{self.host}/api/chat",
                json=payload,
                timeout=120
            )

            response.raise_for_status()

            data = response.json()

            answer = (
                data
                .get("message", {})
                .get("content", "")
                .strip()
            )

            if not answer:

                return (
                    "The CV does not provide enough "
                    "information to answer this question."
                )

            return answer

        except requests.exceptions.ConnectionError:

            return (
                "Error: Could not connect to Ollama. "
                "Please make sure Ollama is running."
            )

        except requests.exceptions.Timeout:

            return (
                "Error: Ollama took too long to "
                "generate the answer."
            )

        except Exception as e:

            return f"Error generating answer: {e}"