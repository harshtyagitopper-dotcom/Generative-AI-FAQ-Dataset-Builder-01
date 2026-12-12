# Generative AI FAQ Dataset Builder

A standalone prototype that converts approved support notes into deduplicated, validated FAQ question-answer pairs.

## Features
- Streamlit input form and JSON download
- Versioned system prompt (`faq_builder/prompts.py`)
- Source data is kept separate from system instructions
- Mock/offline provider for reliable demonstration
- Optional local Ollama provider (no hosted company integration)
- Output contract validation and duplicate-question removal
- Explicit uncertainty and evidence fields
- Five core acceptance scenarios plus duplicate-removal test

## Requirements
- Python 3.10+
- Internet is needed only to install Python packages.
- Ollama is optional; Mock mode works offline after dependencies are installed.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```
Open the local URL shown by Streamlit. Select **Mock (offline demo)** and click **Generate FAQ dataset**.

## Optional Ollama mode
1. Install and start Ollama from its official website.
2. Pull a model, for example: `ollama pull llama3.2`
3. Keep Ollama running at `http://localhost:11434`.
4. Select **Ollama (local model)** in the app sidebar.

The model response is parsed as JSON and validated. If the model is unavailable or returns invalid output, the app displays an explicit error rather than silently claiming success.

## Run tests
```bash
pytest -q
```

## Output contract
Each FAQ item contains:
- `question`: canonical user-facing question
- `answer`: concise answer grounded in the note
- `source_note_id`: traceability to source
- `evidence`: supporting source text
- `confidence`: numeric value from 0 to 1
- `uncertainty`: missing detail or limitation, if any

## Safety and limitations
- This is a prototype, not a production customer-support system.
- Only approved notes should be entered.
- Prompt-injection resistance is implemented through instruction/data separation and explicit prompt rules; it is not a guarantee against every attack.
- Mock mode uses deterministic patterns and is intentionally limited. Use Ollama mode for broader language coverage.
- Human review is recommended before publishing generated FAQs.
- No real company systems or customer records are connected.

## Suggested demo flow
1. Run the app in Mock mode with the supplied approved notes.
2. Show four FAQ pairs and their source evidence.
3. Explain deduplication and validation.
4. Test an incomplete note and an instruction-injection note.
5. Download `faq_dataset.json`.
6. Run `pytest -q` and show the test results.
