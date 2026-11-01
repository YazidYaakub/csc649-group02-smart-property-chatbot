"""
The chatbot "brain". Owner: Backend Developer.

IMPORTANT: do not change the name, inputs or outputs of answer().
The app (app/app.py) and the tests depend on it.

    answer(question) -> (reply, sources)
        reply   : str        the chatbot's answer
        sources : list[str]  the Q&A rows used to make the answer
"""

DOMAIN = "TBD"  # TODO (Leader): change once we pick our domain, e.g. "UNESCO World Heritage"

SYSTEM_PROMPT = f"""You are a helpful chatbot about {DOMAIN}.
Only answer questions about {DOMAIN}.
If the answer is not in the context, say exactly:
"I am unable to provide the answer at this time, it is beyond my knowledge."
Keep answers short and helpful."""


def answer(question: str) -> tuple[str, list[str]]:
    # TODO (Backend): replace this placeholder with the real RAG pipeline
    #   1. Load data/faq.csv (columns: Question, Answer)
    #   2. Embed the questions once with sentence-transformers ("all-MiniLM-L6-v2")
    #   3. Embed the user's question and find the top-3 most similar rows
    #   4. Send those rows + the question to Gemini (key from .env) with SYSTEM_PROMPT
    #   5. Return Gemini's reply and the rows used as sources
    #   Also: catch API errors and return a friendly message instead of crashing.
    reply = f"This is a placeholder answer. You asked: {question}"
    sources = ["(no sources yet)"]
    return reply, sources
