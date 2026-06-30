from textblob import TextBlob

def generate_feedback(score, answer, emotion):
    blob = TextBlob(answer)

    polarity = blob.sentiment.polarity

    if polarity > 0:
        communication = "Good"
    else:
        communication = "Needs Improvement"

    feedback = {
        "technical_score": score,
        "communication": communication,
        "confidence": emotion
    }

    return feedback