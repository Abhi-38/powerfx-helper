# PowerFx Helper
A small model fine-tuned to turn a plain English request plus a table schema into one Power Fx formula.

## Data
Synthetic, template-generated pairs covering common canvas app operations (filter, lookup, patch, delete, aggregate, sort, dates).
The test set uses two tables and a phrasing that do not appear in training.

## Files
- make_data.py: builds train.csv and test.csv
- evaluate.py: exact-match score on test.csv

## Results
| Model | Exact match on test.csv |
|---|---|
| Base model | TO FILL |
| Fine-tuned | TO FILL |

## Limitations
Template data, a limited set of operations, English only. Formulas are compared as text and are not executed in Power Apps.
Check delegation warnings before using a formula on large data sources.
