import pandas as pd
from PyQt6.QtWidgets import QFileDialog

def ingest_file():
    try:
        file_path, _ = QFileDialog.getOpenFileName(
        None,
        "Choose file",
        "",
        "All files (*);;Text files (*.txt);;CSV files (*.csv);;Excel files (*.xlsx)"
    )

        if file_path:
            print(file_path)
        if file_path.endswith('.csv'):
            data = pd.read_csv(file_path)
        elif file_path.endswith('.xlsx'):
            data = pd.read_excel(file_path)
        elif file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as file:
                raw_data = file.read()
            data = pd.DataFrame([raw_data]) # sprawdzić jak wyglądają kolumny w csv i excel
        else:
            raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")
        return data
        
    except Exception as e:
        print(f"Error ingesting file: {e}")
        return None