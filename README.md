# Medical Guidelines Assistant (RAG)

A chatbot that answers questions about public medical guidelines and cites the file and page.

## Problem
Clinical guidelines are long and hard to search. This tool lets you ask in plain language and check the source.

## How it works
1. `ingest.py` splits PDFs into overlapping chunks, embeds them (`all-MiniLM-L6-v2`) and stores them in ChromaDB
2. `rag.py` retrieves the 4 closest chunks and asks Claude to answer using only those
3. `app.py` shows the answer and sources in Gradio
4. `evaluate.py` runs 20 questions (5 of them unanswerable) and writes `results.md`

## Run it
1. `python -m venv .venv`, then `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
2. `pip install -r requirements.txt`
3. `export ANTHROPIC_API_KEY=your_key` (PowerShell: `$env:ANTHROPIC_API_KEY="your_key"`)
4. Save the guideline PDF into `data/`
5. `python app.py`, and `python evaluate.py` for the score

## Data
- WHO, *Guideline for the pharmacological treatment of hypertension in adults* (2021):
  https://www.who.int/publications-detail-redirect/9789240033986
  (see its copyright page for licence terms). No patient data is used.

## Results
Not yet measured.

## Limitations
- Not a medical device and not medical advice
- Text-only: scanned pages and complex tables may be read badly
- Keyword scoring can pass wrong answers, so check `results.md` by hand
- The model can misread a guideline; check the cited PDF page

## Author
boussifaine hajar , boussifainehajar@gmail.conm
