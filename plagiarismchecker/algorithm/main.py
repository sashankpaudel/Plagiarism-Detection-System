"""Check a piece of text for plagiarism against the web."""

import logging
import re

from nltk.corpus import stopwords

from plagiarismchecker.algorithm import webSearch

logger = logging.getLogger(__name__)

SENTENCE_END_RE = re.compile(r"[.!?]")
WORD_RE = re.compile(r"\W+", re.UNICODE)

# Words per search query, minimum words for a query to be worth searching,
# and the maximum number of queries sent per check (API quota).
QUERY_LENGTH = 9
MIN_QUERY_WORDS = 5
MAX_QUERIES = 100


def getQueries(text, n=QUERY_LENGTH):
    """Split ``text`` into search queries of at most ``n`` non-stop-words each."""
    en_stops = set(stopwords.words("english"))
    queries = []
    for sentence in SENTENCE_END_RE.split(text):
        words = [w for w in WORD_RE.split(sentence) if w and w.lower() not in en_stops]
        for start in range(0, len(words), n):
            chunk = words[start : start + n]
            if len(chunk) >= MIN_QUERY_WORDS:
                queries.append(chunk)
    return queries


def findSimilarity(text):
    """Return ``(total_percent, {link: percent})`` for ``text``."""
    queries = [" ".join(words) for words in getQueries(text)][:MAX_QUERIES]
    output, c = {}, {}
    numqueries = len(queries)
    for query in queries:
        output, c, errorCount = webSearch.searchWeb(query, output, c)
        numqueries -= errorCount

    if numqueries <= 0:
        return 0.0, {}

    totalPercent = 0
    outputLink = {}
    prevlink = ""
    for link in output:
        percentage = (output[link] * c[link] * 100) / numqueries
        if percentage > 10:
            totalPercent += percentage
            prevlink = link
            outputLink[link] = percentage
        elif prevlink:
            totalPercent += percentage
            outputLink[prevlink] += percentage
        elif c[link] == 1:
            totalPercent += percentage

    logger.info("Checked %d queries, %.2f%% matched", numqueries, totalPercent)
    return totalPercent, outputLink
