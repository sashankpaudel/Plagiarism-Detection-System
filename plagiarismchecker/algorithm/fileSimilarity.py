"""Compare two documents with term-frequency cosine similarity."""

import math
import re
from collections import Counter

from nltk.corpus import stopwords

WORD_RE = re.compile(r"\w+", re.UNICODE)


def _term_counts(text, stop_words):
    words = WORD_RE.findall(text.lower())
    return Counter(word for word in words if word not in stop_words)


def findFileSimilarity(inputQuery, database):
    """Return the similarity of two texts as a percentage (0-100).

    Stop words are ignored. Returns 0.0 when either text has no meaningful
    words, instead of raising ZeroDivisionError.
    """
    stop_words = set(stopwords.words("english"))
    query_tf = _term_counts(inputQuery, stop_words)
    database_tf = _term_counts(database, stop_words)

    shared = query_tf.keys() & database_tf.keys()
    dot_product = sum(query_tf[word] * database_tf[word] for word in shared)
    query_norm = math.sqrt(sum(count**2 for count in query_tf.values()))
    database_norm = math.sqrt(sum(count**2 for count in database_tf.values()))

    if query_norm == 0 or database_norm == 0:
        return 0.0
    return dot_product / (query_norm * database_norm) * 100
