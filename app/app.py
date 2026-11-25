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
    "What types of properties are listed in Greater Klang Valley?",
    "What is the property price range in Puchong?",
    "Are there condos for sale or rent in Seri Kembangan?",
    "What is the median monthly rent for condos in Cyberjaya?",
    "How many fully furnished properties are listed in Greater Klang Valley?",
    "How many leasehold properties are listed in Greater Klang Valley?",
    "How many schools and cafes are within 3 km of Bandar Kinrara?",
    "How far is the nearest train station from Mont Kiara by car?",
    "How far is the nearest hospital from Presint 11, Putrajaya, by car?",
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
        title="KV Property Chatbot",
        description=(
            "Ask about Klang Valley property prices, locations, and nearby amenities. "
            "Live prices and loan, legal, or financial advice are outside the chatbot's scope."
        ),
        textbox=gr.Textbox(placeholder=EMPTY_INPUT_HINT),
        examples=FAQ_EXAMPLES,
        run_examples_on_click=True,
        cache_examples=False,
    ).launch()
