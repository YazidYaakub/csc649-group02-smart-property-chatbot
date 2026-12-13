---
title: KV Property Chatbot
emoji: 🏘️
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
short_description: Sourced answers on Greater Klang Valley property
python_version: "3.12"
startup_duration_timeout: 30m
---

# KV Property Chatbot

CSC649 Group 02 project. A chatbot that answers residential property questions about Greater Klang Valley from 54 prepared FAQ entries.

- **Retrieval:** `all-MiniLM-L6-v2` (on CPU) finds the 3 closest FAQ entries.
- **Answers:** `nvidia/nemotron-3.5-super-vl:free` via OpenRouter writes a short reply using only those FAQs. The backend checks that every cited FAQ was one of the retrieved entries.
- **Refusals:** live prices, forecasts, and legal, financial or mortgage advice are out of scope.

Source code: https://github.com/YazidYaakub/csc649-group02-smart-property-chatbot
