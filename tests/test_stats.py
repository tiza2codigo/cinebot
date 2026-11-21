from datetime import date

from cinebot.stats import count_genre


def test_counts_per_day():
    day = date(2026, 1, 1)
    count_genre("Terror", day)
    counts = count_genre("terror", day)
    assert counts["terror"] == 2


def test_new_day_starts_at_zero():
    counts = count_genre("Terror", date(2026, 1, 2))
    assert counts["terror"] == 1
