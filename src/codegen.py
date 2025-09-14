# src/codegen.py
def generate_python_script(df, cleaning_steps):
    """
    Generate a Python script that can reproduce the cleaning steps on a given DataFrame.
    """
    script_lines = [
        "import pandas as pd",
        "import numpy as np",
        "",
        "# Load your dataset",
        "df = pd.read_csv('your_dataset.csv')",
        ""
    ]

    for step in cleaning_steps:
        script_lines.append(step)

    script_lines.append("")
    script_lines.append("print('✅ Data cleaned successfully!')")
    
    return "\n".join(script_lines)
