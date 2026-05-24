"""
TextBlob-based autocorrector.
Fast, lightweight spelling correction using statistical word frequencies.
Limitation: No contextual awareness — corrects words in isolation.
"""

import re
from textblob import TextBlob, Word


def _split_tokens(text: str):
    """
    Split text into (word, trailing_punct) pairs so we can correct
    words while preserving punctuation exactly.
    e.g. "hello," → ("hello", ",")
    """
    tokens = []
    for raw in text.split():
        # Separate leading/trailing punctuation
        m = re.match(r'^([^a-zA-Z0-9]*)([a-zA-Z0-9\'-]*)([^a-zA-Z0-9]*)$', raw)
        if m:
            tokens.append((m.group(1), m.group(2), m.group(3), raw))
        else:
            tokens.append(('', raw, '', raw))
    return tokens


def correct_spelling(text: str) -> dict:
    """
    Correct spelling mistakes in the given text using TextBlob.
    Words that TextBlob cannot correct are left unchanged (not dropped).

    Returns dict with:
        - original:  the original text
        - corrected: the full corrected sentence
        - changes:   list of (original_word, corrected_word) tuples
    """
    tokens = _split_tokens(text)
    corrected_parts = []
    changes = []

    for lead, word, trail, raw in tokens:
        if not word:
            corrected_parts.append(raw)
            continue

        # Correct individual word
        try:
            w = Word(word)
            suggestions = w.spellcheck()          # [(word, confidence), ...]
            if suggestions:
                best, confidence = suggestions[0]
                # Only accept correction if reasonably confident
                if confidence > 0.0 and best.lower() != word.lower():
                    # Preserve original capitalisation
                    if word[0].isupper():
                        best = best.capitalize()
                    changes.append((word, best))
                    corrected_parts.append(lead + best + trail)
                else:
                    corrected_parts.append(raw)
            else:
                corrected_parts.append(raw)
        except Exception:
            corrected_parts.append(raw)

    corrected_text = " ".join(corrected_parts)

    return {
        "original": text,
        "corrected": corrected_text,
        "changes": changes,
    }


def get_word_suggestions(word: str, n: int = 5) -> list:
    """
    Get the top-n spelling suggestions for a single word.

    Args:
        word: A potentially misspelled word.
        n:    Number of suggestions to return.

    Returns:
        List of (candidate_word, confidence_score) tuples.
    """
    w = Word(word)
    suggestions = w.spellcheck()   # returns [(word, confidence), ...]
    return suggestions[:n]
