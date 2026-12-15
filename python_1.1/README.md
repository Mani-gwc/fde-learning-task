# Customer CSV Cleaner

A small Python script that validates and cleans customer records from a CSV file and writes the valid records to a JSON file.

## Files

- `main.py` - Reads, validates, cleans, and writes customer records.
- `customer.csv` - Input CSV containing customer data.
- `clean.json` - Generated JSON containing valid customer records.
- `errors.log` - Generated log containing validation errors for rejected rows.

## Requirements

- Python 3
- No third-party packages

## Input Format

`customer.csv` must contain the following columns:

```csv
customer_id,name,email,age,city
```

## Validation Rules

Each row is rejected when it has:

- A missing or non-integer customer ID
- A customer ID that is zero, negative, or duplicated
- A missing name or city
- A missing or invalid email address
- A missing or non-integer age
- An age outside the range 1-120
- Unexpected extra columns

Valid fields are cleaned by trimming surrounding whitespace. Email addresses are converted to lowercase, and customer IDs and ages are converted to integers.

## Usage

Run the script from this folder so that the relative input and output paths resolve correctly:

```bash
cd d:\Learn\python_1.1
python main.py
```

The script:

1. Reads `customer.csv`.
2. Logs rejected rows to `errors.log`.
3. Writes valid records to `clean.json`.
4. Prints the number of valid customers processed.

If `customer.csv` is missing, the script prints `Input file not found`. Other file-processing failures print `File processing failed`.
