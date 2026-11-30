"""Search the web for sentences from the input text using Google Custom Search."""

import logging

from django.conf import settings
from googleapiclient.discovery import build

from plagiarismchecker.algorithm import ConsineSim

logger = logging.getLogger(__name__)

# Only the top results are compared against the query to keep API usage low.
MAX_RESULTS_TO_COMPARE = 5


class SearchNotConfigured(RuntimeError):
    """Raised when the Google API key or search engine ID is missing."""


def _search_resource():
    if not settings.GOOGLE_API_KEY or not settings.GOOGLE_CSE_ID:
        raise SearchNotConfigured(
            "Set GOOGLE_API_KEY and GOOGLE_CSE_ID in your environment or .env file "
            "to enable web search."
        )
    return build("customsearch", "v1", developerKey=settings.GOOGLE_API_KEY).cse()


def searchWeb(text, output, c, resource=None):
    """Search ``text`` and update the per-link hit counts and similarity scores.

    ``output`` maps link -> number of queries that matched it, ``c`` maps
    link -> running average cosine similarity. Returns ``(output, c, errors)``
    where ``errors`` is 1 if the search failed and 0 otherwise.
    """
    try:
        resource = resource or _search_resource()
        result = resource.list(q=text, cx=settings.GOOGLE_CSE_ID).execute()
    except SearchNotConfigured:
        raise
    except Exception:
        logger.exception("Web search failed for query: %s", text)
        return output, c, 1

    if int(result.get("searchInformation", {}).get("totalResults", 0)) == 0:
        return output, c, 0

    maxSim = 0
    itemLink = ""
    for item in result.get("items", [])[:MAX_RESULTS_TO_COMPARE]:
        simValue = ConsineSim.cosineSim(text, item.get("snippet", ""))
        if simValue > maxSim:
            maxSim = simValue
            itemLink = item["link"]
        if item["link"] in output:
            itemLink = item["link"]
            break

    if not itemLink:
        return output, c, 0

    if itemLink in output:
        output[itemLink] += 1
        c[itemLink] = (c[itemLink] * (output[itemLink] - 1) + maxSim) / output[itemLink]
    else:
        output[itemLink] = 1
        c[itemLink] = maxSim
    return output, c, 0
