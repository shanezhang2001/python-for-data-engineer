# Essential Python for Data Engineers — companion files

## Structure
- `ch01-.../` … `ch27-.../` — one folder per chapter, each with
  `chNN_slug.py` (the chapter's code blocks, extracted verbatim in order;
  every example is self-contained) and `chNN_slug.ipynb`.
- Chapters 24 and 27 contain no standalone code blocks in the book;
  their .py files say so.
- `ch22-pandas-essentials/` also has `pandas_dataframe_basics.ipynb`.

## Notebook mapping (6 part notebooks → chapters)
| Notebook | Chapter folders |
|---|---|
| Essential Python Part 1 | ch01–ch05 |
| Essential Python Part 2 | ch06–ch14 |
| Essential Python Part 3 | ch15–ch18 |
| Essential Python Part 4 | ch19–ch24 |
| Essential Python Part 5 | ch25–ch26 |
| Essential Python Part 6 | ch27 |

The same part notebook is copied into each of its chapters, renamed
`chNN_slug.ipynb`, so each chapter folder is self-contained.

## Run
Script: `python3 chNN_slug.py` (Python 3.12+; `pip install -r requirements.txt`
for the pandas chapter). Notebook: upload the .ipynb to Google Colab and Run all.
