from cinebot.nlp import review_sentiment


def test_clear_positive():
    text = "Me encantó la banda sonora. Imprescindible."
    assert review_sentiment(text) == "positive"


def test_clear_negative():
    text = "El guion es un desastre. Una pérdida de tiempo."
    assert review_sentiment(text) == "negative"
