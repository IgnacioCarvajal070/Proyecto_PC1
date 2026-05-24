from datetime import datetime
from pathlib import Path

import polars as pl

INPUT_PATH_TRANSFORMED = "data/processed/transformado.csv"
INPUT_PATH_SUMMARY = "data/processed/resumen.txt"
OUTPUT_PATH_REPORT = "reports/reporte_final.md"


def generate_markdown_table(df: pl.DataFrame) -> str:
    """Genera una tabla en formato Markdown
    a partir del DataFrame proporcionado.
    Args:
        df (pl.DataFrame): DataFrame con los datos de los estudiantes.
    Returns:
        str: Tabla en formato Markdown.
    """
    headers = df.select(pl.exclude("tiene_faltantes")).columns
    header_line = "| " + " | ".join(headers) + " |"
    separator_line = "| " + " | ".join(["---"] * len(headers)) + " |"

    rows_md: list[str] = [header_line, separator_line]
    for row in df.to_dicts():
        approved_status = "Sí" if row["aprobado"] else "No"
        row_str = (
            f"| {row['nombre']} | {row['nota1']} | {row['nota2']} | "
            f"{row['nota3']} | {row['asistencia']}% | {row['promedio']} | "
            f"{approved_status} | {row['categoria']} |"
        )
        rows_md.append(row_str)

    return "\n".join(rows_md)


def generate_imputed_report(df: pl.DataFrame) -> str:
    """Genera un informe sobre los registros
    que tuvieron datos faltantes imputados.
    Args:
        df (pl.DataFrame): DataFrame con los datos de los estudiantes.
    Returns:
        str: Informe sobre los registros con datos faltantes imputados.
    """
    df_imputed = df.filter(pl.col("tiene_faltantes"))
    quantity_imputed = df_imputed.height
    observations: list[str] = [
        f"Cantidad de registros con datos faltantes imputados: {quantity_imputed}\n"
    ]
    if quantity_imputed > 0:
        imputed_names = df_imputed.select(pl.col("nombre")).to_series().to_list()
        for name in imputed_names:
            observations.append(f"- {name}\n")
    else:
        observations.append("No se imputaron datos faltantes en ningún registro.\n")
    return "\n".join(observations)


def generate_final_report(transformed_path: str, summary_path: str, output_path: str) -> None:
    """Genera un informe final en formato Markdown que incluye
    una tabla con los detalles de los estudiantes, un resumen estadístico
    del rendimiento académico y observaciones sobre los datos
    faltantes imputados.
    Args:
        transformed_path (str): Ruta al archivo CSV transformado.
        summary_path (str): Ruta al archivo de resumen estadístico.
        output_path (str): Ruta donde se guardará el informe final.

    """
    df = pl.read_csv(transformed_path)
    with open(summary_path, "r", encoding="utf-8") as f:
        summary_content = f.read()
    markdown_table = generate_markdown_table(df)
    imputed_report = generate_imputed_report(df)
    final_report_content = (
        f"# Informe Final del Rendimiento Académico\n\n"
        f"Generado el {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"## Detalles de los estudiantes\n\n"
        f"{markdown_table}\n\n"
        f"## Resumen estadístico del rendimiento académico\n\n"
        f"{summary_content}\n\n"
        f"## Observaciones sobre datos faltantes\n\n"
        f"{imputed_report}"
    )
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as r:
        r.write(final_report_content)


def main():
    generate_final_report(INPUT_PATH_TRANSFORMED, INPUT_PATH_SUMMARY, OUTPUT_PATH_REPORT)


if __name__ == "__main__":
    main()
