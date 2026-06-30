from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def evaluate_answer(user_answer, correct_answer):
    texts = [user_answer, correct_answer]

    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform(texts)

    similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]

    score = round(similarity * 100, 2)

    return score