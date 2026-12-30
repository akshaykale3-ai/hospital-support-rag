# Sources and licences

Terms checked on 31 December 2026. Read them again before publishing the project.

| Source | Used for | Terms | What we must do |
|---|---|---|---|
| [NHS website](https://www.nhs.uk/nhs-services/): services pages and NHS Health Check | Appointments, emergency, international patients, general | [Open Government Licence v3.0](https://www.nhs.uk/our-policies/terms-and-conditions/) | Show the attribution below. Do not use the NHS logo or suggest that the NHS approves the project |
| [MedlinePlus medical tests](https://medlineplus.gov/lab-tests/) | Health checkups | [Public domain](https://medlineplus.gov/copyright.html) for medical test pages | Credit MedlinePlus. Do not collect the A.D.A.M. encyclopedia, drug pages or images, which are copyrighted |
| Apollo Hospitals public pages | 30 short facts only | Storing website content needs written permission, as the Week 1 brief records | Do not collect the pages. Keep the facts in their own file with a link and date |

## Attribution to show in the app and the report

> Contains public sector information licensed under the Open Government Licence v3.0.
> Source: MedlinePlus, National Library of Medicine.

The NHS terms ask for this wording because we clean and split the text, which counts as adapting it.

## Not used

**Apollo Healthcare Dataset** (7,157 rows). It has one row per patient: patient ID, admission date, diagnosis and bill. It contains no help-centre answers, and its source and licence are not recorded. It stays out of the knowledge base and out of GitHub.

## How the pages are collected

`src/collect_articles.py` reads each website's robots.txt, waits 1.5 seconds between pages, gives an honest project name, and saves the link, date and licence for every article. If a website refuses the script, stop and ask the mentor. Do not work around the refusal.
