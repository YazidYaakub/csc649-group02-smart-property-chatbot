"""
Hugging Face Space launcher. The deploy workflow copies this file to the Space root.

It adds what the free ZeroGPU hardware needs, then runs the normal app in
app/app.py unchanged. Run the app locally with `uv run app/app.py`, not this file.
"""

import spaces  # Must be imported before torch (loaded by sentence-transformers).

import runpy

from src.embedding_index import get_faq_index


@spaces.GPU(duration=1)
def _zerogpu_placeholder():
    """ZeroGPU requires one decorated function. The chatbot runs on CPU and never calls this."""
    return None


# Load MiniLM and the FAQ index at boot so the first question is fast.
get_faq_index()

runpy.run_path("app/app.py", run_name="__main__")
