"""
The chat web page. Owner: Frontend Developer.

Run from the project folder:  python app/app.py
Then open the link it prints, e.g. http://127.0.0.1:7860
"""

import sys
from pathlib import Path

import gradio as gr

# Allow this file to import the backend from src/.
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.chatbot import answer


EMPTY_INPUT_HINT = "Please type a property question or choose one of the examples."

FAQ_EXAMPLES = [
    "Can I find properties in Klang Valley?",
    "Can you help me find properties within a specific price range?",
    "What is the asking price of a terrace house in Taman Sutera, Johor Bahru, Johor?",
    "Is the double-storey house in Taman Desa Jaya furnished?",
    "How many shopping malls and supermarkets are located within a 3 km radius of the USJ Heights?",
]


def respond(message, history):
    question = (message or "").strip()
    if not question:
        return EMPTY_INPUT_HINT

    reply, sources = answer(question)

    if not sources:
        return reply

    source_list = "\n".join(f"- {source}" for source in sources)
    return f"{reply}\n\n**Sources**\n\n{source_list}"


if __name__ == "__main__":
    gr.ChatInterface(
        fn=respond,
        title="Smart Property Chatbot",
        description=(
            "Ask about Malaysian property prices, locations, and nearby amenities. "
            "Live prices and loan, legal, or financial advice are outside the chatbot's scope."
        ),
        textbox=gr.Textbox(placeholder=EMPTY_INPUT_HINT),
        examples=FAQ_EXAMPLES,
        run_examples_on_click=True,
        cache_examples=False,
    ).launch()
