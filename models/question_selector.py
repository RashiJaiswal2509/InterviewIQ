import pandas as pd

technical_df = pd.read_csv("data/interview_questions.csv")
behavioral_df = pd.read_csv("data/behavioral_questions.csv")
company_df = pd.read_csv("data/company_questions.csv")


def get_technical_questions(role):
    return technical_df[technical_df["role"] == role].to_dict("records")


def get_behavioral_questions():
    return behavioral_df.sample(5).to_dict("records")


def get_company_questions(company, role):
    return company_df[
        (company_df["company"] == company) &
        (company_df["role"] == role)
    ].to_dict("records")