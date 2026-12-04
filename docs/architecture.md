# KV Property Chatbot architecture

The chatbot answers Greater Klang Valley property questions from 54 approved FAQ pairs. For each question, it finds the three closest FAQ questions and asks the model on OpenRouter to answer using their recorded facts. Prices and rents describe the dataset at the time it was collected.

## Components

```mermaid
flowchart TD
    ui["Gradio chat"] -->|Question and recent messages| backend["Python backend"]
    backend -->|Question to match| search["MiniLM retrieval"]
    faq["Approved FAQ CSV"] -->|Questions and answers| search
    search -->|Top three FAQ rows| backend
    backend -->|Question and labelled FAQ rows| client["OpenRouter client"]
    client -->|Chat completion| model["Hosted language model"]
    model -->|JSON response| client
    client -->|Reply and source IDs| backend
    backend -->|Reply and any cited questions| ui
```

| Component                                                          | What it does                                                                                                                                                                             |
| ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Gradio interface](../app/app.py)                                  | Passes the latest question and chat history to the backend. It lists cited FAQ questions beneath the reply. |
| [FAQ dataset](../data/faq.csv) and [loader](../src/data_loader.py) | Supply the facts used at runtime. The loader checks the question and answer columns, rejects missing or blank text and duplicate pairs, and requires at least 30 pairs.                  |
| [MiniLM index](../src/embedding_index.py)                          | Encodes FAQ questions on the CPU with `sentence-transformers/all-MiniLM-L6-v2`. The process reuses the model and FAQ vectors across requests.                                            |
| [Python backend](../src/chatbot.py)                                | Ranks FAQ questions by cosine similarity using normalized vectors, builds the prompt from the three closest pairs, and checks the returned reply before returning it to Gradio.              |
| [OpenRouter client](../src/openrouter_api.py) | Sends one HTTPX request to `nvidia/nemotron-3.5-super-vl:free` with a strict JSON schema and a 30-second HTTPX timeout. It extracts the reply for the backend to validate. |

## How a question becomes an answer

```mermaid
flowchart TD
    input["Question in Gradio"] -->|Blank| hint["Show input hint"]
    input -->|Has text| retrieve["Check API key, clarify follow-up if needed, and retrieve FAQs"]
    retrieve -->|Key or retrieval error| error["Show error without sources"]
    retrieve -->|Three matches| prompt["Build prompt with numbered FAQ pairs"]
    prompt --> generate["Request structured JSON from OpenRouter"]
    generate -->|Service or connection error| error
    generate -->|Response received| validate{"Check reply and source IDs"}
    validate -->|Exact refusal| refusal["Show refusal without sources"]
    validate -->|Valid cited IDs| answer["Show answer with cited FAQ questions"]
    validate -->|Unusable response| error
```

With recent chat context, the backend asks OpenRouter for a standalone search question before retrieval. It sends up to four prior text messages. If clarification fails, the app asks for the full question in a new chat. The retrieved FAQs remain the source of property facts.

The model cites a limitation FAQ when it explicitly explains a missing figure, such as a recurring fee. It must refuse when the retrieved FAQs cannot answer the question. For example, a recorded asking price cannot establish today’s price. For an answer, the backend checks that every cited ID belongs to a retrieved row and removes repeated citations. Factual accuracy still requires comparing the reply with the cited FAQ text.
