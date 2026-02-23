import sys
import os
import pandas as pd
import traceback

# Make sure src is in path
sys.path.append(os.path.abspath("."))

from src.data.data_cleaning import aplicar_limpieza


def main():
    try:
        print("Lectura de datos...")
        file_path = "datasets/logs_exp_us.csv"
        if not os.path.exists(file_path):
            file_path = "/datasets/logs_exp_us.csv"
            if not os.path.exists(file_path):
                file_path = "data/raw/logs_exp_us.csv"
                if not os.path.exists(file_path):
                    file_path = "logs_exp_us.csv"

        print(f"File path resolved: {file_path}")
        df = pd.read_csv(file_path, sep="\t")
        print(f"Crudo Shape: {df.shape}")

        print("Aplicando limpieza modular...")
        df_clean = aplicar_limpieza(df)

        print("Guardando clean parquet...")
        os.makedirs("data/processed", exist_ok=True)
        df_clean.to_parquet("data/processed/logs_clean.parquet", index=False)
        print(f"Limpieza finalizada exitosamente. Data Shape: {df_clean.shape}")

    except Exception as e:
        print("Error en ejecución: ", e)
        print(traceback.format_exc())


if __name__ == "__main__":
    main()
