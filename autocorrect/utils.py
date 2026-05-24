"""
Shared utility functions for the autocorrect tool.
"""

import re
from difflib import SequenceMatcher


def highlight_changes(original: str, corrected: str) -> tuple[str, str]:
    """
    Produce HTML-highlighted versions of original and corrected text.
    Changed words are wrapped in <mark> tags.
    Handles sentences of different word counts gracefully.

    Returns:
        (highlighted_original, highlighted_corrected)
    """
    if not original.strip():
        return original, corrected

    orig_words = original.split()
    corr_words = corrected.split()

    # If nothing changed at all, return plain text
    if orig_words == corr_words:
        return original, corrected

    matcher = SequenceMatcher(None, orig_words, corr_words, autojunk=False)
    hl_orig, hl_corr = [], []

    RED   = 'background:#ffe0e0;border-radius:3px;padding:1px 4px'
    GREEN = 'background:#d4f5d4;border-radius:3px;padding:1px 4px'

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            hl_orig.extend(orig_words[i1:i2])
            hl_corr.extend(corr_words[j1:j2])
        elif tag == "replace":
            hl_orig.extend(f'<mark style="{RED}">{w}</mark>' for w in orig_words[i1:i2])
            hl_corr.extend(f'<mark style="{GREEN}">{w}</mark>' for w in corr_words[j1:j2])
        elif tag == "delete":
            hl_orig.extend(f'<mark style="{RED}">{w}</mark>' for w in orig_words[i1:i2])
        elif tag == "insert":
            hl_corr.extend(f'<mark style="{GREEN}">{w}</mark>' for w in corr_words[j1:j2])

    return " ".join(hl_orig), " ".join(hl_corr)


def word_error_rate(original: str, corrected: str, reference: str) -> float:
    """
    Compute Word Error Rate between the corrected text and a reference.
    WER = (S + D + I) / N  where S=substitutions, D=deletions, I=insertions.

    Args:
        original: The original (potentially erroneous) text.
        corrected: The autocorrected output.
        reference: The ground-truth correct text.

    Returns:
        WER as a float between 0 and 1 (lower is better).
    """
    ref_words = reference.lower().split()
    hyp_words = corrected.lower().split()
    n = len(ref_words)

    if n == 0:
        return 0.0

    # DP edit-distance on word level
    dp = list(range(len(hyp_words) + 1))
    for i, rw in enumerate(ref_words):
        new_dp = [i + 1]
        for j, hw in enumerate(hyp_words):
            if rw == hw:
                new_dp.append(dp[j])
            else:
                new_dp.append(1 + min(dp[j], dp[j + 1], new_dp[-1]))
        dp = new_dp

    return dp[len(hyp_words)] / n


def count_changes(changes: list) -> int:
    """Return the total number of corrections made."""
    return len(changes)


def format_change_report(changes: list, mode: str = "textblob") -> str:
    """
    Produce a human-readable change report.

    Args:
        changes: The changes list from a corrector result dict.
        mode: 'textblob' or 'bert'

    Returns:
        A formatted string report.
    """
    if not changes:
        return "✅ No corrections needed."

    lines = [f"📝 {len(changes)} correction(s) made:\n"]
    for i, ch in enumerate(changes, 1):
        if mode == "bert":
            lines.append(
                f"  {i}. '{ch['original_word']}' → '{ch['corrected_word']}' "
                f"(BERT confidence: {ch['confidence']:.1%})"
            )
        else:
            orig, corr = ch
            lines.append(f"  {i}. '{orig}' → '{corr}'")

    return "\n".join(lines)
