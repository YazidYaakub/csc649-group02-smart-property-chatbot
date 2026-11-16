"""
The chat web page. Owner: Frontend Developer.

Run from the project folder:  python app/app.py
Then open the link it prints, e.g. http://127.0.0.1:7860
"""

import sys
from pathlib import Path

# Let this file find the src/ folder
sys.path.append(str(Path(__file__).resolve().parent.parent))

import gradio as gr

from src.chatbot import answer


def respond(message, history):
    # TODO (Frontend): if the message is empty, show a friendly hint
    #   e.g. "Please type a question. Try: ..."
    reply, sources = answer(message)
    # TODO (Frontend): make the sources look nicer
    return reply + "\n\n**Sources:**\n" + "\n".join(f"- {s}" for s in sources)


gr.ChatInterface(
    fn=respond,
    title="Smart Property Chatbot",  # TODO (Frontend): change once we pick our domain
    description="Ask me a question.",  # TODO (Frontend): explain what the bot can help with
    # TODO (Frontend): add example questions with examples=[...]
).launch()
