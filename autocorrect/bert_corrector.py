"""
BERT-based context-aware autocorrector.

Uses a masked language model (bert-base-uncased) to predict the most
contextually appropriate word at each position, then compares it against
the original to detect likely errors — including real-word errors like
'shirt' → 'short' that pure spelling checkers miss.
"""

from __future__ import annotations

import re
from typing import Optional

_pipeline = None  # lazy-loaded to avoid slow startup


def _load_pipeline():
    """Load the fill-mask pipeline once, reuse it afterward."""
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        _pipeline = pipeline(
            "fill-mask",
            model="bert-base-uncased",
            top_k=10,
        )
    return _pipeline


def _tokenize(text: str) -> list[str]:
    """Split text into word tokens, keeping punctuation attached."""
    return text.split()


def correct_with_bert(
    text: str,
    confidence_threshold: float = 0.15,
    max_corrections: int = 10,
) -> dict:
    """
    Use BERT fill-mask to detect and correct contextually wrong words.

    For each word in the sentence the function:
      1. Replaces that word with [MASK].
      2. Asks BERT to predict the most likely word in context.
      3. If the top prediction differs from the original word AND its
         confidence exceeds the threshold, flags it as a correction.

    Args:
        text: Input sentence.
        confidence_threshold: Minimum BERT confidence to accept a correction.
        max_corrections: Safety cap — don't fix more than this many words
                         (avoids over-correcting grammatically complex text).

    Returns:
        dict with keys:
            - original: original text
            - corrected: corrected text
            - changes: list of dicts {position, original_word, corrected_word, confidence}
            - model: "bert-base-uncased"
    """
    pipe = _load_pipeline()
    words = _tokenize(text)
    corrected_words = list(words)
    changes = []

    for i, word in enumerate(words):
        if len(changes) >= max_corrections:
            break

        # Skip very short words and pure punctuation
        clean_word = word.strip(".,!?;:'\"").lower()
        if len(clean_word) <= 1 or not clean_word.isalpha():
            continue

        # Build masked sentence
        masked_words = list(words)
        masked_words[i] = "[MASK]"
        masked_sentence = " ".join(masked_words)

        try:
            predictions = pipe(masked_sentence)
        except Exception:
            continue  # Skip if BERT fails on this token

        if not predictions:
            continue

        top = predictions[0]
        predicted_word: str = top["token_str"].strip()
        confidence: float = top["score"]

        # Accept correction if:
        #   • BERT's top prediction differs from the original word
        #   • Confidence is above threshold
        #   • Prediction is a real alphabetical word
        if (
            predicted_word.lower() != clean_word
            and confidence >= confidence_threshold
            and predicted_word.isalpha()
        ):
            # Preserve original capitalisation style
            if word[0].isupper():
                predicted_word = predicted_word.capitalize()

            corrected_words[i] = predicted_word
            changes.append(
                {
                    "position": i,
                    "original_word": word,
                    "corrected_word": predicted_word,
                    "confidence": round(confidence, 4),
                }
            )

    corrected_text = " ".join(corrected_words)
    return {
        "original": text,
        "corrected": corrected_text,
        "changes": changes,
        "model": "bert-base-uncased",
    }


def get_top_predictions(text: str, word_index: int, top_k: int = 5) -> list[dict]:
    """
    Return BERT's top-k fill-mask predictions for a specific word position.

    Args:
        text: Full sentence.
        word_index: Index of the word to mask.
        top_k: How many predictions to return.

    Returns:
        List of dicts: {word, score}
    """
    pipe = _load_pipeline()
    words = _tokenize(text)

    if word_index >= len(words):
        return []

    words[word_index] = "[MASK]"
    masked_sentence = " ".join(words)

    try:
        predictions = pipe(masked_sentence)
    except Exception:
        return []

    return [
        {"word": p["token_str"].strip(), "score": round(p["score"], 4)}
        for p in predictions[:top_k]
    ]
