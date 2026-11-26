# Data sources

The Domain Specialist prepared **54 question-answer pairs** in [faq.csv](faq.csv), focused on Greater Klang Valley property information for Selangor, Kuala Lumpur and Putrajaya. The chatbot loads this curated FAQ for retrieval and context for the model on OpenRouter.

## Source datasets

The source CSVs were obtained from three public Kaggle datasets:

| Local file | Source | Source data rows |
| --- | --- | ---: |
| [Malaysia_property_data.csv](Malaysia_property_data.csv) | [Malaysia Residential Real Estate](https://www.kaggle.com/datasets/octopus69/malaysia-residential-real-estate) | 7,353 |
| [mudah-apartment-kl-selangor.csv](mudah-apartment-kl-selangor.csv) | [Rent Pricing Kuala Lumpur, Malaysia](https://www.kaggle.com/datasets/ariewijaya/rent-pricing-kuala-lumpur-malaysi) | 19,991 |
| [malaysia_house_price_data_2025.csv](malaysia_house_price_data_2025.csv) | [House Prices in Malaysia 2025](https://www.kaggle.com/datasets/lyhatt/house-prices-in-malaysia-2025) | 2,000 |

Counts above describe the full source files, excluding headers. The FAQ's aggregate Greater Klang Valley sales answers describe a **filtered subset of 3,030 sales records**. The broader source files and the curated FAQ have different geographic coverage. Asking prices, advertised monthly rents and 2025 township transaction statistics are distinct measures; retain the stated geography and property type when quoting them.

## FAQ preparation and use

The current revision changed the original 39-pair FAQ to 54 pairs: 22 exact Q&A pairs were retained, 17 earlier questions removed and 32 new questions added. Earlier Penang, Johor and Sabah examples are outside current FAQ coverage. Source files remain available for provenance; the runtime does not query or recalculate them.

The loader checks `Question` and `Answer` columns, missing/blank cells, duplicate pairs and a minimum of 30 valid pairs, then trims whitespace. MiniLM embeds the FAQ questions and retrieves the top three matches. OpenRouter receives up to four recent text messages to clarify a follow-up, then receives the question and retrieved FAQs to generate a reply. The raw datasets stay local. Restart the app after FAQ changes to rebuild the index.

The evaluation checks generated replies against the prepared FAQ text. It does not independently verify every source calculation. The Domain Specialist remains responsible for factual accuracy, location matching and aggregate definitions. Prices and amenities describe dataset snapshots and do not establish current market conditions or availability.

Repository-wide personal-data/sanitisation review, including retained Git history and referenced material, remains open with the data owners before public release. FAQ-only retrieval does not establish that all raw source files are cleared for publication.

See the [README Dataset section](../README.md#4-dataset) for the dataset overview, the [README Evaluation section](../README.md#7-evaluation) for current and historical results, and the [evaluation report](../docs/evaluation.md) for detailed evidence and limitations.
