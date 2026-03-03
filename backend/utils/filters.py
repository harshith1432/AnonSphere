TOXIC_KEYWORDS = ['badword1', 'badword2', 'spam'] # Simplified list

def is_toxic(text):
    text = text.lower()
    for word in TOXIC_KEYWORDS:
        if word in text:
            return True
    return False

def analyze_sentiment(text):
    # Placeholder for AI Sentiment Analysis
    # Return 'positive', 'neutral', or 'negative'
    return 'neutral'
