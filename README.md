# CaseTrail · Document review evaluation

A company number passed a source check as a legal name. The software correctly flagged a false claim, but following its suggested correction would have put eight digits in the name field.

I developed CaseTrail to help reviewers trace a supplier detail back to the exact passage in a PDF. I linked each review decision to the version of the document the reviewer saw. This repository contains the evaluation code. The application and its data store stay private.

[Explore three recorded examples](https://oguzhantanrikulu.github.io/work/casetrail.html#demo) · [Read the method](docs/method.md) · [Inspect the field scores](data/casetrail-results.csv)

## Run locally

Python 3.9 or later, standard library only. Run from the repository root. No credentials, network or model downloads are needed.

```sh
python report.py
python report.py --case 9
python -m unittest discover -s tests
```

The first command calculates the tables below. The second runs a supplier-number rule on one fictional record. Try case 2 for a direct match and case 14 for a second wrong-party error.

## What the source check cost

I examined the trade-off between reducing false alerts and missing genuine conflicts. The evaluation compares the same saved RoBERTa answers across 18 PDF inputs from 16 publications. The verifier removed every false conflict alert and eight of nine genuine alerts. Only two definite decisions remained, both on the same input.

| Outcome | Before | After |
| --- | ---: | ---: |
| Definite decisions out of 72 | 35 | 2 |
| False conflict alerts out of 62 non-conflicts | 14 | 0 |
| True alerts out of 10 conflicts | 9 | 1 |
| True alerts with an exact correction out of 10 | 6 | 0 |
| Exact values out of 40 present | 18 | 1 |

The only remaining alert concerned the company name in B01. The recorded demo shows why the number in A02 was rejected despite matching the reference. The metric counting alerts with exact corrections was added after the pilot. The tables use saved scores and audit flags. The original PDF extraction and verification steps are outside this repository.

## Could a better reader fix this?

Of 40 present values, 33 appeared in the extracted text, 27 on one line and only two in a form the original verifier could accept. Just one of those two belonged to a conflicting claim. The report counts [saved audit flags](data/reachability.csv).

In a separate check **before verification**, rules adapted to the documents and a recorded model reading each matched 39 of 40 values. Both missed an address by punctuation. The rules were adapted to these documents. Performance on unseen documents remains unknown.

## When a fallback misses the mistake

In [case 9](data/suppliers.json), the text gives the manufacturer's number but omits the contracted supplier's number. The rule returns the manufacturer's number. A fallback that runs only on empty answers never sees that mistake.

| 20 fictional cases | Correct of 10 present | Missed | Wrong suggestions for 10 absent |
| --- | ---: | ---: | ---: |
| Local rule | 5 | 5 | 2 |
| Use saved reader answer when rule is empty | 10 | 0 | 2 |
| Saved reader alone | 10 | 0 | 0 |

The fallback used 13 recorded answers. The rule was selected after looking at the results. One AI agent wrote the fictional examples and their reference answers. Another agent from the same model family saw only the text and produced the recorded answers. The scores describe these cases only. No reviewer time, real-world approval rate or service cost was measured.

## What you can check

- Run [the rule](supplier.py) on text and inspect each answer against the supplied reference.
- Recompute counts from [recorded scores](data/casetrail-results.csv) and test the distinction between alerts and corrections.
- Read [the method and boundaries](docs/method.md) for the earlier Luna pilot, data preparation, limitations and excluded material.

The code makes no model calls. The examples are for review and testing only. Do not use this rule to approve supplier records.

## Test identifiers and reuse

All bracketed TEST names and associated numbers in the 20 supplier examples are test identifiers. The numeric strings preserve the original formats, including leading zeroes. Never use them to identify a real organisation. Names and numbers were replaced consistently in the text, reference values and saved answers. The model was not rerun. The original rule produced equivalent results on all 20 edited records after applying the same mapping. This does not predict how a model would answer the edited prompts.

The [MIT licence](LICENSE) applies only to the original evaluation code and tests listed in [Rights and sources](RIGHTS.md). Data, report excerpts and third-party materials are excluded. The three report demonstrations on the website use real public sources. They are separate from the 20 fictional supplier records.
