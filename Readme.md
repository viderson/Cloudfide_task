# Cloudfide Recruitment Task - Virtual Columns

This project provides a utility for calculating and adding virtual columns to a pandas DataFrame based on string mathematical expressions.

## Features

The solution includes two functional implementations in `src/solution.py`:

1.  **`add_virtual_column`**: The primary solution. It uses strict regex parsing to support binary operations (`column_a` (+, -, *) `column_b`).
2.  **`add_virtual_column_with_eval`**: An advanced alternative using the `pandas.eval()` engine. It supports:
    * Chained operations (e.g., `a + b * c`).
    * Scalar values (e.g., `price * 1.23`).
    * Standard mathematical order of operations (PEMDAS).

## Requirements

* Python >= 3.8
* pandas

You can install the dependencies using:
```bash
pip install -r requirements.txt