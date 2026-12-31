# Project charter: Hospital Support Assistant

**Owner:** Akshay Kale | **Programme:** Hands-On Project and Internship, Batch 4 | **Version:** draft for mentor approval

**Problem.** Patients and families ask the same questions about appointments, checkups, emergencies and hospital visits. The answers are spread over many pages, and a general chatbot may invent a policy.

**Solution.** A chatbot that answers only from a collected set of help-centre articles, links the source for every claim, and says "I can't answer that from the help centre" when the articles do not support an answer.

**Users.** Patients, family members, international patients and hospital support teams.

**Knowledge base.** 161 articles collected on 31 December 2026: 111 NHS services pages (Open Government Licence v3.0) and 50 MedlinePlus medical tests (public domain). The NHS pages describe services in England. The idea is inspired by Apollo Hospitals, but this is not an Apollo product, and NHS rules are never shown as Apollo rules. 30 Apollo facts are kept in a separate, labelled file.

| In scope | Out of scope |
|---|---|
| How to book, change or cancel appointments | Diagnosis, reading reports, medicine advice |
| Checkups, common tests and preparation | Live doctor slots or real bookings |
| Access and charges for overseas visitors | Private patient records |
| Who to call in an emergency | Hospital policies that no article supports |
| Visiting, admission, transport, complaints | Anything not related to hospital support |

**Emergency rule.** Emergency numbers will be fixed in code and chosen by country. They are never taken from a retrieved article, because the NHS pages give the number for England (999), while Apollo lists 1066 and India's national number is 112.

**Success targets.** Proposed, not achieved.

| Metric | Target |
|---|---|
| Retrieval hit-rate@5 | at least 85% |
| Faithfulness | at least 90% |
| Hallucination rate (manual audit) | below 5% |
| Correct refusals on unsupported questions | at least 90% |
| Wrong refusals on answerable questions | below 10% |
| Citations that point to a retrieved article | 100% |

**Tools.** Python, pandas, ChromaDB, LlamaIndex, RAGAS, FastAPI. LangGraph and Streamlit are optional additions to the road map.

**Main risks.** Few international patient articles; health terms that patients word differently; pages that change after collection.

**Approval.** Mentor: ____________________  Date: ____________
