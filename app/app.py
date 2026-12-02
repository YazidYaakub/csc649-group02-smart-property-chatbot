"""
The chat web page. Owner: Frontend Developer.

Run from the project folder:  python app/app.py
Then open the link it prints, e.g. http://127.0.0.1:7860
"""

import logging
import sys
from contextvars import ContextVar
from pathlib import Path
from uuid import uuid4

import gradio as gr

# Allow this file to import the backend from src/.
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.chatbot import answer


EMPTY_INPUT_HINT = "Please type a property question or choose one of the examples."
chat_logger = logging.getLogger("chat")
chat_turn = ContextVar("chat_turn", default="-")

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


def add_chat_turn(record: logging.LogRecord) -> bool:
    record.chat_turn = chat_turn.get()
    return True


def text_history(history):
    """Convert Gradio text blocks to plain text for the backend."""
    messages = []
    for message in history or []:
        content = message.get("content")
        if isinstance(content, list):
            content = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            )

        if isinstance(content, str) and content.strip():
            messages.append({"role": message["role"], "content": content})

    return messages


def respond(message, history):
    question = (message or "").strip()
    if not question:
        return EMPTY_INPUT_HINT

    token = chat_turn.set(uuid4().hex[:8])
    try:
        chat_logger.info("USER %r", question)
        reply, sources = answer(question, history=text_history(history))
        chat_logger.info("ASSISTANT %r | sources=%r", reply, sources)
    finally:
        chat_turn.reset(token)

    if not sources:
        return reply

    source_list = "\n".join(f"- {source}" for source in sources)
    return f"{reply}\n\n**Sources**\n\n{source_list}"


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.WARNING,
        format="%(asctime)s %(levelname)-7s [%(chat_turn)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        force=True,
    )
    for handler in logging.getLogger().handlers:
        handler.addFilter(add_chat_turn)
    chat_logger.setLevel(logging.INFO)
    logger = logging.getLogger("src.chatbot")
    logger.setLevel(logging.INFO)
    logger.info("KV Property Chatbot starting")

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
