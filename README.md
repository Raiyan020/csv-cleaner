# CSV Cleaner

A small Python tool that cleans messy customer spreadsheets (CSV files) in seconds.

## What it fixes

- Extra spaces and inconsistent capitalization in names
- Lowercases emails and flags invalid ones
- Standardizes phone numbers to (555) 123-4567
- Converts many date formats to YYYY-MM-DD
- Strips currency symbols and commas from amounts
- Removes blank rows and duplicate people
- Flags rows it can't fix, instead of guessing

## How to use it

1. Install Python from python.org.
2. Put `cleaner.py` and your CSV file in the same folder.
3. Open a terminal in that folder and run: `python cleaner.py`
4. Type the name of your CSV file when asked.

It creates two new files and never changes your original:
- `yourfile-cleaned.csv`, the cleaned data
- `yourfile-issues.csv`, rows that need a human to check

## Try it

`messy-customers.csv` is a fake sample file you can use to see how it works.

## Notes

- Dates like 01/07/2026 are read as month/day (US style).
- Provided as-is, with no guarantees. Always check results before relying on them.