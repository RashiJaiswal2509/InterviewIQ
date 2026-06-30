import matplotlib
matplotlib.use("Agg")   # non-GUI backend

import sqlite3
import matplotlib.pyplot as plt


def plot_progress():
    conn = sqlite3.connect("sessions.db")
    cursor = conn.cursor()

    cursor.execute("SELECT score FROM sessions")
    scores = cursor.fetchall()

    conn.close()

    scores = [score[0] for score in scores]

    plt.figure(figsize=(8, 5))
    plt.plot(scores, marker="o")
    plt.xlabel("Session Number")
    plt.ylabel("Score")
    plt.title("Interview Progress")

    plt.savefig("static/progress.png")
    plt.close()