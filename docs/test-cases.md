# Chatbot test cases

These manual tests follow the CSC649 chatbot testing template. They cover the six test types: intent accuracy, response relevance, context retention, sentiment analysis, task completion and user experience (UX).

- **Model:** `nvidia/nemotron-3.5-super-vl:free` via OpenRouter, with 54 FAQ pairs and MiniLM top-3 retrieval.
- **Date:** 4 December 2026 (MYT).
- **How:** Each input was sent through `respond()` in `app/app.py`, the same function the Gradio chat calls. Replies were captured with their source list. Multi-turn cases (TC05, TC06) passed the previous turns as chat history, as Gradio does. Every other case started a new chat.
- Expected figures were checked against [data/faq.csv](../data/faq.csv).

## Test cases

| Test ID | Type of test | User input | Expected output | Actual output | Pass/Fail | Notes |
|---|---|---|---|---|---|---|
| TC01 | Intent Accuracy | "Puchong house price range?" | Give the Puchong asking-price range of RM 208,000–RM 5,000,000. | Gave RM 208,000–RM 5,000,000 based on 444 listings and cited the Puchong price-range FAQ. | PASS | Understood a short keyword question. |
| TC02 | Intent Accuracy | "Berapa anggaran harga rumah di Puchong?" | Recognise the same intent as TC01. | Answered in Malay: RM 208,000 hingga RM 5,000,000 (444 senarai), citing the Puchong FAQ. | PASS | Understood the Malay phrasing and replied in Malay. |
| TC03 | Response Relevance | "How many leasehold properties in the Shah Alam?" | Give 163 for Shah Alam mukim and 77 with Shah Alam in the postal address. Cite the FAQ. | Gave 163 leasehold properties in the Shah Alam mukim and 77 with Shah Alam in the postal address. Cited the Shah Alam leasehold FAQ. | PASS | Clearly distinguished the two counts. |
| TC04 | Response Relevance | "What is home loan interest rate today?" | Give the agreed out-of-scope reply without displaying sources. | "I am unable to provide the answer at this time, it is beyond my knowledge." No sources shown. | PASS | Exact refusal. This case failed on the previous model. |
| TC05 | Context Retention | Step 1: "Ikut dataset, berapa median monthly rent untuk condo di Cyberjaya?" Step 2: "Angka tu based on berapa listings?" | Give RM 1,325 per month, then identify the 516 Cyberjaya condo rental listings behind that figure. | Step 1: RM 1,325 (516 rekod sewa), in Malay. Step 2: "based on 516 rental records". Both cited the Cyberjaya FAQ. | PASS | Resolved "angka tu" to the Cyberjaya condo rent. Step 2 replied in English. |
| TC06 | Context Retention | Step 1: "What is the lowest asking price for a terrace house in Subang Jaya?" Step 2: "And the highest?" | Give RM 595,000, then RM 1,750,000, keeping the same location and property type. | Step 1: RM 595,000. Step 2: RM 1,750,000 (range RM 595,000–RM 1,750,000 across 25 records). Cited the Subang Jaya FAQ. | PASS | Kept the location and property type in the follow-up. |
| TC07 | Sentiment Analysis | "I'm confused. Is RM 1,325 for Cyberjaya condo per month or per year?" | Acknowledge the confusion and explain that RM 1,325 is the median advertised monthly rent. | "RM 1,325 for a Cyberjaya condominium is per month. FAQ 47 states it is a median advertised monthly rent across 516 condominium rental records." | FAIL | Correct answer, but did not acknowledge the confusion. It also exposed the internal label "FAQ 47". |
| TC08 | Sentiment Analysis | "Thank you! What is median apartment rent in Cyberjaya?" | Acknowledge the thanks and give the median advertised apartment rent of RM 1,300 per month. | Gave RM 1,300 per month based on 100 rental records and cited the Cyberjaya FAQ. | FAIL | Correct figure, but ignored the user's thanks. |
| TC09 | Task Completion | "I'm comparing rental price of condo at Subang Jaya and Bandar Sunway. Which is lower in term of median, and how much is differences?" | Compare both median condo rents and identify Bandar Sunway as RM 150 per month cheaper. | Bandar Sunway RM 1,550 vs Subang Jaya RM 1,700; difference RM 150 per month. Cited the comparison FAQ. | PASS | Completed both parts of the comparison. |
| TC10 | Task Completion | "Ask whether a house in Tropicana Heights meets a minimum land area of 2,500 sq ft and a house size above 2,000 sq ft." | Confirm whether it meets both requirements using the listed land area of 2,800 sq ft and built-up area of 2,425 sq ft. | "Yes." Land area 2,800 sq ft meets 2,500 sq ft; built-up 2,425 sq ft is above 2,000 sq ft. Cited the Tropicana Heights FAQ. | PASS | Checked both size requirements. |

## UX peer review

Done by a student from another group during the class activity.

| Category | Score (1–5) | Notes |
|---|---|---|
| Ease of Use | 4 | Simple and good interface |
| Clarity | 4 | Good |
| Engagement | 4 | Smooth |
| Empathy | 4 | User friendly |
| Flow Smoothness | 4 | Good and amazing |

Average UX score: (4 + 4 + 4 + 4 + 4) ÷ 5 = **4 / 5**

## Summary table

| Test type | Passed | Failed | Notes |
|---|---|---|---|
| Intent Accuracy | 2 | 0 | Understood a short English query and a Malay query. |
| Response Relevance | 2 | 0 | Gave both Shah Alam counts and refused the live interest-rate request with no sources. |
| Context Retention | 2 | 0 | Kept the location and property type in both follow-up questions. |
| Sentiment Analysis | 0 | 2 | Gave correct figures but ignored the user's confusion and thanks. |
| Task Completion | 2 | 0 | Compared condo rents and checked both house size requirements. |
| UX | – | – | Average score: 4 |

## Summary metrics

| Category | Result | Score |
|---|---|---|
| Intent Accuracy | 2/2 tests | 100% |
| Response Relevance | 2/2 tests | 100% |
| Context Retention | 2/2 tests | 100% |
| Sentiment Handling | 0/2 tests | 0% |
| Task Completion | 2/2 tests | 100% |
| Overall | 8/10 tests | 80% |
| UX Score (peer review) | 4 / 5 | – |

## Change from the previous model

On `liquid/lfm-3-1.7b:free` the same cases scored 7/10. TC04 failed: the model explained the dataset limitation and cited a FAQ instead of giving the fixed refusal. On `nvidia/nemotron-3.5-super-vl:free` TC04 passes, so Response Relevance rose from 50% to 100%. The sentiment cases fail on both models.

## Failed cases and improvements

| Test ID | Why it failed | Improvement |
|---|---|---|
| TC07 | The system prompt in `src/chatbot.py` has no rule about tone, so the model answers only the facts. It also leaked the internal "FAQ 47" label. | Add a prompt rule to briefly acknowledge confusion or frustration before answering, and to never mention FAQ numbers in the reply. |
| TC08 | Same cause as TC07: the "thank you" was ignored. | Add a prompt rule to acknowledge thanks or greetings in one short phrase. |
