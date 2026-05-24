from pathlib import Path

import polars as pl

INPUT_PATH = "data/interim/validado.csv"
OUTPUT_CSV_PATH = "data/interim/imputado.csv"


def impute_data(entry_path: str) -> pl.DataFrame:
    """Imputa los valores faltantes en las columnas de notas y asistencia.
    Args:
        entry_path: Ruta del archivo CSV de entrada.
    Returns:
        DataFrame con los datos imputados.
    """
    df = pl.read_csv(entry_path)
    grades_col = ["nota1", "nota2", "nota3"]
    imputed_expressions = [
        pl.col(col).fill_null(pl.col(col).median()).alias(col) for col in grades_col
    ]

    imputed_expressions.append(
        pl.col("asistencia").fill_null(pl.col("asistencia").mean()).round(0).cast(pl.Int64)
    )

    df_imputed = df.with_columns(imputed_expressions)
    return df_imputed


def main():
    df_imputed = impute_data(INPUT_PATH)
    Path(OUTPUT_CSV_PATH).parent.mkdir(parents=True, exist_ok=True)
    df_imputed.write_csv(OUTPUT_CSV_PATH)


if __name__ == "__main__":
    main()
