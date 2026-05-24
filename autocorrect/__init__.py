"""
autocorrect — TextBlob + BERT autocorrection package.
"""

from .textblob_corrector import correct_spelling, get_word_suggestions
from .bert_corrector import correct_with_bert, get_top_predictions
from .utils import highlight_changes, format_change_report, count_changes

__all__ = [
    "correct_spelling",
    "get_word_suggestions",
    "correct_with_bert",
    "get_top_predictions",
    "highlight_changes",
    "format_change_report",
    "count_changes",
]
