# src/utils.py
'''import io

def to_bytes_download(df, file_format="csv"):
    """
    Convert a Pandas DataFrame into downloadable bytes.
    
    Parameters:
    - df: Pandas DataFrame
    - file_format: 'csv' or 'excel'
    
    Returns:
    - BytesIO object that can be used for download in Streamlit
    """
    buffer = io.BytesIO()

    if file_format == "csv":
        buffer.write(df.to_csv(index=False).encode("utf-8"))
    elif file_format in ["xlsx", "excel"]:
        # Excel export requires openpyxl installed
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="CleanedData")
    else:
        raise ValueError("Unsupported format. Use 'csv' or 'excel'.")
    
    buffer.seek(0)
    return buffer
'''


import io
import pandas as pd

def to_bytes_download(df, file_format="csv"):
    """
    Convert a Pandas DataFrame into downloadable bytes.
    
    Parameters:
    - df: Pandas DataFrame
    - file_format: 'csv' or 'excel'
    
    Returns:
    - BytesIO object that can be used for download in Streamlit
    """
    buffer = io.BytesIO()

    if file_format == "csv":
        buffer.write(df.to_csv(index=False).encode("utf-8"))
    elif file_format in ["xlsx", "excel"]:
        # Excel export requires openpyxl installed
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="CleanedData")
    else:
        raise ValueError("Unsupported format. Use 'csv' or 'excel'.")
    
    buffer.seek(0)
    return buffer
