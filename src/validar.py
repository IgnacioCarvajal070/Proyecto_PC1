from pathlib import Path

import polars as pl

INPUT_PATH = "data/raw/estudiantes.csv"
OUTPUT_CSV_PATH = "data/interim/validado.csv"
OUTPUT_TXT_PATH = "data/interim/reporte_validacion.txt"


def proccess_data(entry_path: str) -> pl.DataFrame:
    """Procesa los datos de entrada y devuelve un DataFrame validado.
    Args:
        entry_path: Ruta del archivo CSV de entrada.
    Returns:
        DataFrame con los datos validados.
    """
    df = pl.read_csv(entry_path)
    df_validated = df.with_columns(pl.any_horizontal(pl.all().is_null()).alias("tiene_faltantes"))
    return df_validated


def save_results(df: pl.DataFrame, results_path: str) -> None:
    """Guarda los resultados de la validación en un archivo de texto,
    indicando los valores faltantes y los valores fuera del rango esperado.
    Args:
        df: DataFrame con los datos validados.
        results_path: Ruta del archivo donde se guardarán los resultados.
    """
    results_line: list[str] = ["Resultados de la validación de datos:"]
    results_line.append("Valores faltantes por columna:")
    null_count = df.select(pl.all().null_count()).to_dicts()[0]
    for column, count in null_count.items():
        if column != "tiene_faltantes":
            results_line.append(f"{column}: {count}")
    results_line.append("")
    results_line.append("Estudiantes con datos faltantes:")
    missing_data_students = (
        df.filter(pl.col("tiene_faltantes")).select(pl.col("nombre")).to_series().to_list()
    )

    if missing_data_students:
        for student in missing_data_students:
            results_line.append(f"{student}")
    else:
        results_line.append("No hay estudiantes con datos faltantes.")
    results_line.append("")

    results_line.append("Valores fuera del rango esperado")
    grades_col = ["nota1", "nota2", "nota3"]
    anomaly_found = False

    for grade in grades_col:
        out_of_range_grades = df.filter(
            pl.col(grade).is_not_null() & ((pl.col(grade) < 1.0) | (pl.col(grade) > 7.0))
        )
        if out_of_range_grades.height > 0:
            anomaly_found = True
            for student in out_of_range_grades.to_dicts():
                results_line.append(f"{student['nombre']} tiene {grade} = {student[grade]}")
    out_of_range_attenadance = df.filter(
        pl.col("asistencia").is_not_null()
        & ((pl.col("asistencia") < 0) | (pl.col("asistencia") > 100))
    )
    if out_of_range_attenadance.height > 0:
        anomaly_found = True
        for student in out_of_range_attenadance.to_dicts():
            results_line.append(f"{student['nombre']} asistencia = {student['asistencia']}")

    if not anomaly_found:
        results_line.append("No se encontraron valores fuera del rango esperado.")

    Path(results_path).parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, "w", encoding="utf-8") as f:
        f.write("\n".join(results_line))


def main():
    df_validated = proccess_data(INPUT_PATH)
    Path(OUTPUT_CSV_PATH).parent.mkdir(parents=True, exist_ok=True)
    df_validated.write_csv(OUTPUT_CSV_PATH)
    save_results(df_validated, OUTPUT_TXT_PATH)


if __name__ == "__main__":
    main()
