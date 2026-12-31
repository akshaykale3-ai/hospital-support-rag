"""Week 1, final step: link the questions to their articles and check the exit gate.

    python src/check_week1.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "eval" / "draft_questions.csv"
REQUIRED = ["article_id", "title", "category", "section", "text", "source_url", "collected_date", "licence"]


def same_form(url):
    return str(url).strip().rstrip("/").lower()


def link_questions(questions, articles):
    """Fill gold_article_id by matching each question's source address to the articles."""
    ids = {same_form(u): i for u, i in zip(articles["source_url"], articles["article_id"])}
    questions = questions.copy()
    questions["gold_article_id"] = [ids.get(same_form(u), "") for u in questions["source_url"]]
    return questions


def patient_files(folder):
    """Names of CSV or Excel files that have a patient ID column, even if the file was renamed."""
    found = []
    for path in sorted(folder.rglob("*")):
        if ".venv" in path.parts or path.name.startswith("~$"):
            continue
        if path.suffix == ".csv":
            columns = pd.read_csv(path, nrows=0).columns
        elif path.suffix == ".xlsx":
            columns = [c for sheet in pd.read_excel(path, sheet_name=None, nrows=0).values() for c in sheet]
        else:
            continue
        if any(str(c).lower().replace(" ", "_") == "patient_id" for c in columns):
            found.append(path.name)
    return found


def main():
    corpus = ROOT / "data" / "cleaned" / "hospital_cleaned.csv"
    if not corpus.exists():
        raise SystemExit("hospital_cleaned.csv not found. Run collect_articles.py, then data_cleaning.py.")
    articles = pd.read_csv(corpus)
    questions = link_questions(pd.read_csv(QUESTIONS), articles)
    questions.to_csv(QUESTIONS, index=False, encoding="utf-8-sig")
    unlinked = questions.loc[questions["gold_article_id"] == "", "question_id"].tolist()

    patients = patient_files(ROOT)
    checks = {
        f"At least 100 articles (have {len(articles)})": len(articles) >= 100,
        "All required columns are present": set(REQUIRED) <= set(articles.columns),
        "Every article ID is unique": articles["article_id"].is_unique,
        "No missing text, source link, date or licence":
            not articles[["text", "source_url", "collected_date", "licence"]].isnull().any().any(),
        "All five categories have articles": articles["category"].nunique() == 5,
        f"20 questions linked to an article (not linked: {unlinked or 'none'})":
            len(questions) >= 20 and not unlinked,
        f"No patient-level data in the project folder (found: {patients or 'none'})": not patients,
        "EDA findings written (run the notebook)": (ROOT / "reports" / "eda_findings.md").exists(),
    }
    for name, passed in checks.items():
        print("PASS " if passed else "FAIL ", name)
    print("\nStill needs a person: mentor approval of the corpus and the charter.")
    raise SystemExit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()
