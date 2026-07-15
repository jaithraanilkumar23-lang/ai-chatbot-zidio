"""
sentiment_utils.py
Simple sentiment analysis helper using TextBlob.
Returns a label (Positive / Negative / Neutral) and a polarity score.
"""

from textblob import TextBlob


def analyze_sentiment(text: str) -> dict:
    """
    Analyzes the sentiment of a piece of text.

    Returns a dict like:
    {
        "label": "Positive",
        "polarity": 0.42,
        "emoji": "😊"
    }
    """
    if not text or not text.strip():
        return {"label": "Neutral", "polarity": 0.0, "emoji": "😐"}

    blob = TextBlob(text)
    polarity = blob.sentiment.polarity  # ranges from -1 (negative) to +1 (positive)

    if polarity > 0.1:
        label = "Positive"
        emoji = "😊"
    elif polarity < -0.1:
        label = "Negative"
        emoji = "😟"
    else:
        label = "Neutral"
        emoji = "😐"

    return {
        "label": label,
        "polarity": round(polarity, 3),
        "emoji": emoji,
    }


# Quick standalone test
if __name__ == "__main__":
    test_messages = [
        "I absolutely love this chatbot, it's amazing!",
        "This is so frustrating, nothing works.",
        "The weather today is cloudy.",
    ]

    for msg in test_messages:
        result = analyze_sentiment(msg)
        print(f"Message: {msg}")
        print(f"Sentiment: {result}\n")