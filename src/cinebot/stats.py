"""Los géneros que piden los usuarios, contados día a día."""
import logging
from collections import Counter
from datetime import date

logger = logging.getLogger(__name__)
daily: dict[date, Counter] = {}


def count_genre(genre: str, day: date | None = None) -> Counter:
    day = day or date.today()
    counts = daily.setdefault(day, Counter())
    counts[genre.lower()] += 1
    logger.info("Géneros del %s: %s", day, dict(counts.most_common()))
    return counts
