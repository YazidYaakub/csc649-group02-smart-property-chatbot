# KV Property Chatbot architecture

The chatbot answers Greater Klang Valley property questions from 54 approved FAQ pairs. For each question, it finds the three closest FAQ questions and asks Gemini to answer using their recorded facts. Prices and rents describe the dataset at the time it was collected.

## Components

```mermaid
flowchart TD
    ui["Gradio chat"] -->|Current question| backend["Python backend"]
    backend -->|Question to match| search["MiniLM retrieval"]
    faq["Approved FAQ CSV"] -->|Questions and answers| search
    search -->|Top three FAQ rows| backend
    backend -->|Question and labelled FAQ rows| model["Gemini API"]
    model -->|Reply and source IDs| backend
    backend -->|Reply and any cited questions| ui
```

| Component                                                          | What it does                                                                                                                                                                             |
| ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Gradio interface](../app/app.py)                                  | Sends the latest question. When an answer has sources, it lists the cited FAQ questions beneath the reply.                                                                               |
| [FAQ dataset](../data/faq.csv) and [loader](../src/data_loader.py) | Supply the facts used at runtime. The loader checks the question and answer columns, rejects missing or blank text and duplicate pairs, and requires at least 30 pairs.                  |
| [MiniLM index](../src/embedding_index.py)                          | Encodes FAQ questions on the CPU with `sentence-transformers/all-MiniLM-L6-v2`. The process reuses the model and FAQ vectors across requests.                                            |
| [Python backend](../src/chatbot.py)                                | Ranks FAQ questions by cosine similarity using normalized vectors, builds the prompt from the three closest pairs, and checks Gemini’s reply before returning it to Gradio.              |
| Gemini API                                                         | Uses `gemini-3.6-flash` to generate a JSON reply with integer source IDs. Each attempt has a 120-second timeout. Transient server or transport errors can trigger one retry with backoff. HTTP 429 stops immediately. The app leaves temperature at the provider default. |

## How a question becomes an answer

```mermaid
flowchart TD
    input["Question in Gradio"] -->|Blank| hint["Show input hint"]
    input -->|Has text| retrieve["Check API key and retrieve FAQs"]
    retrieve -->|Key or retrieval error| error["Show error without sources"]
    retrieve -->|Three matches| prompt["Build prompt with numbered FAQ pairs"]
    prompt --> generate["Ask Gemini for a reply and source IDs"]
    generate -->|Service or connection error| error
    generate -->|Response received| validate{"Check reply and source IDs"}
    validate -->|Exact refusal| refusal["Show refusal without sources"]
    validate -->|Valid cited IDs| answer["Show answer with cited FAQ questions"]
    validate -->|Unusable response| error
```

Gemini is instructed to refuse when the retrieved FAQs cannot answer the question. For example, a recorded asking price cannot establish today’s price. For an answer, the backend checks that every cited ID belongs to a retrieved row and removes repeated citations. Factual accuracy still requires comparing the reply with the cited FAQ text.
