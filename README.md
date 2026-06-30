# InterviewIQ – AI-Powered Interview Preparation Platform

## Overview

InterviewIQ is an AI-based interview preparation platform designed to help users practice mock interviews, improve communication skills, analyze confidence, and track performance.

It provides personalized interview questions based on the user's selected role, target company, and uploaded resume.

---

## Features

* Resume Upload & Analysis (PDF)
* Role-based Interview Questions
* Company-specific Questions
* Behavioral Questions
* Speech-to-Text Answer Input
* Emotion Detection using Face Analysis
* Technical Answer Evaluation
* Communication Quality Analysis
* Confidence Tracking
* Performance Dashboard
* Progress Graph Visualization
* PDF Interview Report Generation
* User Authentication System
* Google Login Integration
* Forgot Password via Email Reset

---

## Tech Stack

### Frontend

* HTML5
* CSS3
* JavaScript

### Backend

* Python
* Flask

### Database

* SQLite3

### AI / ML Libraries

* SpeechRecognition
* DeepFace
* PyPDF2
* Matplotlib
* scikit-learn

### Authentication

* Flask-Dance (Google OAuth)
* Flask-Mail

## Installation

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run the Project

```bash
python app.py
```
---

## How It Works

1. User signs up / logs in
2. Uploads resume
3. Selects target role & company
4. AI generates interview questions
5. User answers via text or speech
6. Optional face image upload for emotion detection
7. AI evaluates answers
8. Dashboard tracks progress
9. PDF report generated

---

## Future Improvements

* Real-time webcam emotion detection
* Live voice interview simulation
* AI-generated personalized feedback
* Difficulty level selection
* More company datasets
* Leaderboard system

---

## Author

Rashi Jaiswal

---

## License

This project is for educational and learning purposes.
