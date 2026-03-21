import pandas as pd
import re


def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    """
    Calculates a new column based on a mathematical expression between two existing columns.

    This function performs strict validation on input types, column names, and the 
    expression format. It supports basic arithmetic (+, -, *) between two columns 
    that must follow the naming convention: only letters and underscores.

    Args:
        df (pd.DataFrame): The source DataFrame. All existing columns must follow 
            the [a-zA-Z_] naming convention.
        role (str): A string expression representing the operation (e.g., "col_a * col_b").
            Currently supports binary operations between two column names.
        new_column (str): The name for the resulting column. Must follow 
            the [a-zA-Z_] naming convention.

    Returns:
        pd.DataFrame: A new DataFrame with the added column if all validations pass; 
            otherwise, an empty DataFrame.

    Design Decisions & Future Considerations:
    1. Validation: Added explicit `isinstance` checks to ensure robustness against 
       malformed pipeline inputs.
    2. Scalability: Current regex-based parsing is limited to binary operations (A op B).
       - QUESTION: Should support for chained operations (e.g., "a + b + c") be added?
       - QUESTION: Should scalar operations (e.g., "price * 1.15") be supported?
       I prepared additional solution.
    3. Performance: Uses `df.copy()` to maintain immutability. For multi-gigabyte 
       datasets, an 'inplace' modification flag might be a preferred optimization.
    4. Type Safety: Wrapped in a try-except block to catch `TypeError` if column 
       content is not numeric (e.g., multiplying strings).
    """

    if not isinstance(df, pd.DataFrame) or not isinstance(role, str) or not isinstance(new_column, str):
        return pd.DataFrame([])
    
    pattern_name = r'^[a-zA-Z_]+$'
    if not re.fullmatch(pattern_name, new_column):
        return pd.DataFrame([])

    if not all(isinstance(col, str) and re.fullmatch(pattern_name, col) for col in df.columns):
        return pd.DataFrame([])
    
    pattern_role = r'^\s*([a-zA-Z_]+)\s*([\+\-\*])\s*([a-zA-Z_]+)\s*$' 
    match = re.fullmatch(pattern_role, role)
    if not match:
        return pd.DataFrame([])

    left_col, operator, right_col = match.groups()
    existing_cols = set(df.columns) #fast lookup

    if left_col not in existing_cols or right_col not in existing_cols:
        return pd.DataFrame([])

    df_result = df.copy() #if df is very big we should rethink modyfing orginal df

    try:
        if operator == '+':
            df_result[new_column] = df[left_col] + df[right_col]
        elif operator == '-':
            df_result[new_column] = df[left_col] - df[right_col]
        elif operator == '*':
            df_result[new_column] = df[left_col] * df[right_col]
    except Exception: 
        # Handle potential TypeError if columns have incompatible data types (e.g., string + int)
        return pd.DataFrame([])
    
    return df_result

def add_virtual_column_with_eval(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    """
    Additional solution
    Advanced version using pandas.eval() to support:
    - Chained operations (e.g., 'a + b * c')
    - Scalar values (e.g., 'price * 1.23')
    - Standard mathematical order of operations
    """
    if not isinstance(df, pd.DataFrame) or not isinstance(role, str) or not isinstance(new_column, str):
        return pd.DataFrame([])

    pattern_name = r'^[a-zA-Z_]+$'
    if not re.fullmatch(pattern_name, new_column):
        return pd.DataFrame([])

    if not all(isinstance(col, str) and re.fullmatch(pattern_name, col) for col in df.columns):
        return pd.DataFrame([])

    if not re.fullmatch(r'^[a-zA-Z0-9_\s\+\-\*\.]+$', role):
        return pd.DataFrame([])


    used_identifiers = re.findall(r'[a-zA-Z_]+', role)
    if not all(col in df.columns for col in used_identifiers):
        return pd.DataFrame([])
    try:
        df_result = df.copy()
        df_result[new_column] = df_result.eval(role)
        return df_result
    except Exception:
        return pd.DataFrame([])

