# Hospital Support Assistant

A customer-support RAG assistant that answers hospital questions
from help-centre articles, shows its sources, and refuses when the
articles do not support an answer.

This is a student project. It is not an official product of
Apollo Hospitals, the NHS or MedlinePlus. It gives no medical advice.

## Status
Week 1 of 6: data collection, cleaning and EDA

## Data source
- NHS website, services pages: 111 articles, Open Government Licence v3.0
- MedlinePlus, medical tests: 50 articles, public domain
- Date collected: 31 December 2026

## Setup
1. Install uv and Git
2. Run: uv sync
3. Copy .env.example to .env and add your own keys

## Folders
- data: raw and cleaned articles
- src: Python scripts
- eval: test questions
- api: FastAPI service
- notebooks: refresher and EDA
- reports: charter and reports

## Results
To be added in Week 4