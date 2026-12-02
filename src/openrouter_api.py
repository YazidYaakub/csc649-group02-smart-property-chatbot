import httpx

OPENROUTER_MODEL = "nvidia/nemotron-3.5-super-vl:free"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def generate_reply(key: str, instructions: str, prompt: str, schema: dict) -> str:
    response = httpx.post(
        OPENROUTER_URL,
        headers={"Authorization": f"Bearer {key}"},
        json={
            "model": OPENROUTER_MODEL,
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": prompt},
            ],
            "provider": {"require_parameters": True},
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "faq_answer",
                    "strict": True,
                    "schema": {**schema, "additionalProperties": False},
                },
            },
        },
        timeout=30.0,
    )
    response.raise_for_status()

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as error:
        raise ValueError("OpenRouter returned an invalid response.") from error

    if not isinstance(content, str) or not content.strip():
        raise ValueError("OpenRouter returned no answer.")

    return content
