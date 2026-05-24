# ✍️ Autocorrect AI Tool

> An intelligent autocorrect application combining **TextBlob** (fast spelling correction) and **BERT** (context-aware correction), served via a **Streamlit** web app.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![TextBlob](https://img.shields.io/badge/TextBlob-0.18.0-green)
![Transformers](https://img.shields.io/badge/HuggingFace-Transformers-yellow?logo=huggingface)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35.0-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Demo](#-demo)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Setup & Installation](#-setup--installation)
- [Usage](#-usage)
- [Known Limitations](#-known-limitations)
- [Dependencies](#-dependencies)
- [Contributing](#-contributing)

---

## 🔍 Overview

Autocorrect is one of the most widely used AI applications in everyday life. This project builds a full-featured autocorrect tool using two complementary approaches:

- **TextBlob** — A lightweight, fast spell-checker that uses statistical word-frequency analysis. Great for pure misspellings like `lokks → looks`, but has no understanding of word context.
- **BERT** (`bert-base-uncased`) — A pre-trained transformer model that understands the surrounding context of every word. It can catch subtle real-word errors like `I like your short` → `I like your shirt` that a dictionary-based checker would miss entirely.

Both models are exposed through an interactive **Streamlit** web app, allowing users to compare their outputs side-by-side and tune BERT's confidence threshold in real time.

---

## 🎥 Demo

```
Input:   "I like your short, it lokks amazeng on you."

TextBlob Output: "I like your short, it looks amazing on you."
                  ↑ fixes spelling but misses 'short' → 'shirt'

BERT Output:     "I like your shirt, it looks amazing on you."
                  ↑ understands context and fixes the real-word error
```

---

## ✨ Features

- **Dual-mode correction** — choose TextBlob, BERT, or both side-by-side
- **Visual diff highlighting** — changed words are highlighted in green (corrections) and red (originals)
- **Confidence tuning** — adjustable BERT threshold slider to control aggressiveness
- **Change report** — human-readable summary of every correction made
- **Single-word spell checker** — get ranked spelling suggestions for any word
- **Word Error Rate (WER)** — evaluate correction quality against a reference string
- **Pre-loaded examples** — try the tool instantly with built-in example sentences
- **Python API** — use the correctors programmatically without the UI

---

## 📁 Project Structure

```
autocorrect_tool/
├── app.py                        # Streamlit web app (entry point)
├── requirements.txt              # Python dependencies
├── README.md
└── autocorrect/
    ├── __init__.py               # Package exports
    ├── textblob_corrector.py     # TextBlob-based spelling correction
    ├── bert_corrector.py         # BERT fill-mask context-aware correction
    └── utils.py                  # Highlighting, WER, and formatting helpers
```

---

## 🧠 How It Works

### TextBlob Corrector (`textblob_corrector.py`)

Uses statistical word-frequency data from a large English corpus. For each word, it calls `Word.spellcheck()` to retrieve ranked spelling candidates and picks the most confident suggestion.

- ✅ **Pros:** Instant, no GPU required, zero model download
- ❌ **Cons:** Context-blind — cannot detect real-word errors where both spellings are valid English words (e.g., `short` vs `shirt`)

### BERT Corrector (`bert_corrector.py`)

Loads `bert-base-uncased` via Hugging Face Transformers and runs it as a **fill-mask** pipeline. For every word in the sentence:

1. The word is replaced with `[MASK]`.
2. BERT predicts the most contextually probable word for that position.
3. If the top prediction differs from the original **and** the confidence exceeds the threshold, the correction is accepted.

- ✅ **Pros:** Understands context, catches real-word errors, powerful NLP backbone
- ⚠️ **Cons:** Downloads ~440 MB on first run; slower on CPU (~2–5 seconds per sentence)

### Utils (`utils.py`)

| Function | Purpose |
|---|---|
| `highlight_changes()` | Produces red/green HTML diffs between original and corrected text |
| `word_error_rate()` | Computes WER against a ground-truth reference using word-level edit distance |
| `format_change_report()` | Returns a human-readable summary of all corrections |
| `count_changes()` | Returns the total number of corrections made |

---

## 🚀 Setup & Installation

### Prerequisites

- Python 3.9 or higher
- pip

### 1. Clone the repository

```bash
git clone https://github.com/your-username/autocorrect-ai-tool.git
cd autocorrect-ai-tool
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download TextBlob corpora (one-time setup)

```bash
python -m textblob.download_corpora
```

### 5. Run the Streamlit app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

> **Note:** The first time you select **BERT** mode, the model (`bert-base-uncased`, ~440 MB) will be downloaded automatically from Hugging Face. Subsequent runs load it from cache.

---

## 💻 Usage

### Web App

The Streamlit app offers three modes via the sidebar:

| Mode | Description |
|---|---|
| **TextBlob (Fast)** | Instant spelling correction, no model download |
| **BERT (Context-Aware)** | Slower but catches real-word errors; confidence threshold is adjustable |
| **Both (Compare)** | Run both models and see results side-by-side |

### Python API (no UI)

You can use the correctors directly in your own Python scripts:

```python
# --- TextBlob ---
from autocorrect import correct_spelling

result = correct_spelling("I like your short, it lokks amazeng.")
print(result["corrected"])  # I like your short, it looks amazing.
print(result["changes"])    # [('lokks', 'looks'), ('amazeng', 'amazing')]

# --- BERT ---
from autocorrect import correct_with_bert

result = correct_with_bert(
    "I like your short, it looks amazing.",
    confidence_threshold=0.15
)
print(result["corrected"])  # I like your shirt, it looks amazing.
print(result["changes"])
# [{'position': 3, 'original_word': 'short', 'corrected_word': 'shirt', 'confidence': 0.312}]

# --- Word Suggestions ---
from autocorrect import get_word_suggestions

print(get_word_suggestions("amazeng"))
# [('amazing', 0.98), ('amazon', 0.01), ...]

# --- Word Error Rate ---
from autocorrect.utils import word_error_rate

wer = word_error_rate(
    original="I like your short, it lokks amazeng.",
    corrected="I like your shirt, it looks amazing.",
    reference="I like your shirt, it looks amazing."
)
print(f"WER: {wer:.2%}")  # WER: 0.00%
```

---

## ⚠️ Known Limitations

| Issue | TextBlob | BERT |
|---|---|---|
| Real-word errors (`"short"` vs `"shirt"`) | ❌ Cannot detect | ✅ Often detects |
| Pure spelling errors (`"lokks"`) | ✅ Fixes reliably | ⚠️ May or may not fix |
| Speed | ✅ Instant | ⚠️ ~2–5s per sentence on CPU |
| Grammar correction | ❌ No | ⚠️ Partial |
| Over-correction risk | Low | Medium — tune the threshold |
| Handles context between words | ❌ No | ✅ Yes |
| Model size | Tiny | ~440 MB download |

---

## 📦 Dependencies

| Library | Version | Purpose |
|---|---|---|
| `textblob` | 0.18.0 | Spelling correction & word suggestions |
| `transformers` | 4.40.2 | BERT fill-mask pipeline |
| `torch` | 2.3.0 | PyTorch backend for Transformers |
| `streamlit` | 1.35.0 | Interactive web UI |
| `nltk` | 3.8.1 | Tokenization utilities |

Install all at once:

```bash
pip install -r requirements.txt
```

---

## 🤝 Contributing

Contributions are welcome! Here are some ideas to extend the project:

- Add grammar correction using `language-tool-python`
- Support multi-language correction
- Swap `bert-base-uncased` for a larger or fine-tuned model
- Add a batch processing mode for correcting documents
- Export correction reports to CSV or PDF

To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Built with <a href="https://textblob.readthedocs.io/">TextBlob</a> ·
  <a href="https://huggingface.co/bert-base-uncased">BERT</a> ·
  <a href="https://streamlit.io/">Streamlit</a>
</p>