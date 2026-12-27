# How to read the results

[Back to the report](../README.md)

## 4 December 2026 · Field decisions

The evaluation used 18 PDF inputs from 16 publications. Some were excerpts from the same publication. Two were earlier pilots. Four fields per input give 72 claims across legal name, company number, registered address and insurance expiry. Some claims were deliberately altered. Machine-curated references had no independent human adjudication.

The key in both CSVs is (pdf_id, field). The [field file](../data/casetrail-results.csv) is a snapshot of the [portfolio CSV](https://oguzhantanrikulu.github.io/work/casetrail-results.csv). The references contain 30 supported claims, 10 conflicts and 32 missing fields. Seventeen missing fields are insurance dates. Document-free shortcuts are possible because placeholder claims recur across sources.

- **Definite** counts supported and conflicting. A missing answer and an insufficiently supported answer are distinct. Neither is a binary decision.
- **True alert** requires conflicting for both decision and reference. Other conflict alerts are false. An exact correction additionally requires a value match on that same row.
- **Value match** is 1 or 0 for a present field and blank for an absent one. Scoring normalised Unicode, case, whitespace and terminal periods or semicolons. Missing values do not earn extraction credit.
- **Luna** is a different workflow. One of 40 present values matched after verification. The CSV contains no rejected raw Luna proposals, so it cannot isolate model errors. Do not compare that figure directly with unverified candidates.

## 19 December · Retrospective checks

The [audit file](../data/reachability.csv) contains four binary indicators for each present reference. The first two record presence in normalised text and within one line. The next records whether the value fits the whole line or its complete suffix after the first colon. The last records acceptance of a single exact value by the v1 verifier. The two reachable rows are B01 company number and B02 registered address. Only the latter conflicts with the claim. An incorrect value could still trigger an alert.

The audit used the original extraction and verification modules at revision 3d582d5 with pypdf 6.21.4. This package has no PDFs, original claims or private verifier modules. It can count the flags, not independently establish them.

The last two field-file columns score proposals from adapted rules and a separate reader given the texts without the key. The labels are match, mismatch and correctly_blank. These are exploratory pre-verification results. The rule missed the B01 address and the reader missed A02. No unseen-document accuracy can be inferred.

## Supplier examples

[Twenty fictional excerpts](../data/suppliers.json) are the final group from a separate text exercise, distinct from the four synthetic PDFs on the site. An AI agent prepared the excerpts and reference answers. A second AI agent from the same model family saw only the text and supplied the recorded answers. The exact generation process cannot be replayed here. The selected rule uses local labels and nearby role words. It shares logic with other historical variants. It does not resolve legal identity.

Each id identifies an example. The rule receives only example text. expected is the intended current supplier number and recorded is the mapped value of the archived reader answer. A null reference means the text does not establish a single number. A null prediction means no suggestion. Leading zeroes matter. The fallback keeps any nonempty rule answer. Otherwise it substitutes the saved answer. This is an offline calculation.

All bracketed TEST names and associated numbers in the 20 supplier examples are test identifiers. The numeric strings preserve the original formats, including leading zeroes. Never use them to identify a real organisation.

Names and numbers were replaced consistently in the text, reference values and saved answers. The model was not rerun. The original rule produced equivalent results on all 20 edited records after applying the same mapping. This does not predict how a model would answer the edited prompts. The two number pairs in cases 8 and 12 retain the digit transpositions. The two names in case 18 still refer to one entity. Earlier edits to incidental details in 4, 15 and 19 remain in effect. The private lookup table is excluded.
