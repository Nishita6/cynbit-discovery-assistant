# Cynbit project discovery assistant

AI/ML Engineer Intern assessment prepared for Nishita Gupta. This candidate prototype uses public company material and synthetic project enquiries. It produces an internal brief for the person preparing a discovery call.

## Review the assessment

1. [AI Opportunity Report](reports/AI_Opportunity_Report.pdf) compares three possible projects and gives a pilot business case.
2. [Python prototype](discovery.py) ranks four service areas, identifies words behind each suggestion, and proposes a discovery question. It can return a public case link when enough terms match.
3. [Technical Approach Report](reports/Technical_Approach_Report.pdf) explains the model, data flow, evaluation, three observed failures and pilot plan.

## Technical setup notes for the candidate portal

Use Python 3.10 or newer. Tested with Python 3.12.16. From the repository folder, run the following commands. The demo uses the standard library and bundled catalogue. It runs offline with no API key or package installation.

```sh
python discovery.py "Our store pages barely appear in local search. Can customers find the nearest branch?"
python evaluate.py
```

The first command should suggest digital marketing and technical SEO, link the TrendMart case and ask which user action counts as a conversion. Use `python discovery.py` for interactive input or pass another enquiry in quotes. On Windows, `py -3` can be used in place of `python`.

Try a request that needs clarification:

```sh
python discovery.py "Can we talk about a project?"
```

This returns `review` and a question about the task the prospect wants to change. Route suggestions are for a human reviewer. Similarity scores express text overlap. They do not estimate the likelihood of a sale.

## Reproduce the evaluation

`evaluation.csv` contains 20 examples with a single expected service and eight that call for clarification. `python evaluate.py` prints the baseline, retrieval metrics and every mismatch. The prototype matched 25 of 28 expected decisions. The keyword baseline matched 13. The cases are illustrative and were authored alongside the catalogue. Live performance remains unmeasured.

## Source data

`catalog.json` contains 12 original descriptions grouped under four service routes and four curated case references. Edit this file to update the vocabulary, evidence or questions. The two TF-IDF indices rebuild on startup. The canonical service and case URLs are included in the file.

Sources: [Cynbit services](https://www.cynbit.in/services), [project enquiry](https://www.cynbit.in/contact), and [case studies](https://www.cynbit.in/case-studies). Additional business research appears in the opportunity report.
