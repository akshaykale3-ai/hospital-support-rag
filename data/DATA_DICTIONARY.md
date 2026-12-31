# Data dictionary

## data/cleaned/hospital_cleaned.csv (one row per article)

| Column | Type | Meaning |
|---|---|---|
| article_id | text | Unique ID. Prefix shows the category: APT, HC, INT, EMG, GEN |
| title | text | Page heading |
| category | text | Appointments, Health checkups, International patients, Emergency or General. Set from the page address |
| section | text | Part of the website, for example "hospitals > going into hospital" |
| text | text | Cleaned article. `##` and `###` mark headings, `-` marks list items |
| source_url | text | Original page |
| source | text | NHS website or MedlinePlus |
| licence | text | Reuse terms |
| last_reviewed | text | Review date printed on the page. Empty if the page shows none |
| collected_date | date | Day we downloaded the page |
| word_count | number | Words in `text` |
| is_short | true/false | Under 50 words. Flag for review, not deleted |
| near_duplicate_of | text | ID of an earlier article with 0.90 or higher text similarity. Empty if none |
| has_contact_details | true/false | Contains an email or a phone number of 10 to 13 digits. Check that it belongs to an organisation, not a person |

Article IDs are numbered after sorting by address, so they can change if you collect again. **Freeze the file once your mentor approves it.**

## data/raw/apollo_facts_30.xlsx (30 Apollo facts, one row per fact)

Kept separate from the articles. Columns: ID, Service, Topic, Fact, Source link, Checked on. The facts are short summaries in our own words, not official Apollo content.

## eval/draft_questions.csv

| Column | Meaning |
|---|---|
| question_id, category, question | The customer question |
| expected_answer | Short reference answer in our own words |
| gold_article_id | Article that answers it. Filled by `src/check_week1.py` |
| source_url | Page that supports the answer |
| status | answerable |
| answer_checked_on | Day the answer was compared with the page |

## eval/draft_questions_apollo.csv (20 questions about Apollo)

| Column | Meaning |
|---|---|
| question_id, category, question, expected_answer | The question and its reference answer |
| source_id | Apollo fact ID, or the MedlinePlus article |
| source_url, source_checked_on | Page that supports the answer, and when it was read |
| status | answerable |

## eval/apollo_questions_150.csv (150 questions, 30 for each agent)

| Column | Meaning |
|---|---|
| question_id | Agent letter and number, for example A03 is Appointment question 3 |
| agent, question | From the original question list |
| chatbot_answer | The answer we want. It says so when our facts do not cover the question |
| source_id, source_url | Apollo facts used. Empty when no fact was used |

These two files are for testing. They are not loaded into the knowledge base.
