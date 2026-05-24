from pathlib import Path

import polars as pl

INPUT_PATH = "data/interim/imputado.csv"
OUTPUT_CSV_PATH = "data/processed/transformado.csv"


def transform_data(entry_path: str) -> pl.DataFrame:
    """Transforma los datos calculando el promedio de las notas y clasificando
    a los estudiantes.
    Args:
        entry_path (str): Ruta al archivo CSV de entrada.
    Returns:
        pl.DataFrame: DataFrame transformado con las nuevas columnas.
    """
    df = pl.read_csv(entry_path)
    df_mean = df.with_columns(
        pl.mean_horizontal(["nota1", "nota2", "nota3"]).round(2).alias("promedio")
    )

    df_transformed = df_mean.with_columns(
        (pl.col("promedio") >= 4.0).alias("aprobado"),
        pl.when(pl.col("promedio") >= 6.0)
        .then(pl.lit("Destacado"))
        .when(pl.col("promedio") >= 4.0)
        .then(pl.lit("Aprobado"))
        .otherwise(pl.lit("Reprobado"))
        .alias("categoria"),
    )
    return df_transformed


def main():
    df_transformed = transform_data(INPUT_PATH)
    Path(OUTPUT_CSV_PATH).parent.mkdir(parents=True, exist_ok=True)
    df_transformed.write_csv(OUTPUT_CSV_PATH)


if __name__ == "__main__":
    main()
