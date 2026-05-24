from pathlib import Path

import polars as pl

INPUT_PATH = "data/processed/transformado.csv"
OUTPUT_CSV_PATH = "data/processed/resumen.txt"


def calculate_summary(df: pl.DataFrame) -> dict[str, float | int]:
    """Calcula un resumen estadístico del rendimiento académico
    de los estudiantes.
    Args:
        df (pl.DataFrame): DataFrame con los datos transformados.
    Returns:
        dict[str, float | int]: Diccionario con las métricas calculadas.
    """
    total_students = df.height
    average_grade = df.select(pl.col("promedio")).mean().item()
    minimum_grade = df.select(pl.col("promedio")).min().item()
    maximum_grade = df.select(pl.col("promedio")).max().item()
    approved_students_rate = (df.select(pl.col("aprobado")).mean() * 100).item()
    approved_students = df.filter(pl.col("categoria") == "Aprobado").height
    reproved_students = df.filter(pl.col("categoria") == "Reprobado").height
    outstanding_students = df.filter(pl.col("categoria") == "Destacado").height
    attendance_rate = (df.select(pl.col("asistencia")).mean()).item()
    return {
        "total_students": total_students,
        "average_grade": average_grade,
        "minimum_grade": minimum_grade,
        "maximum_grade": maximum_grade,
        "approved_students_rate": approved_students_rate,
        "approved_students": approved_students,
        "reproved_students": reproved_students,
        "outstanding_students": outstanding_students,
        "attendance_rate": attendance_rate,
    }


def generate_summary_report(entry_path: str, output_path: str) -> None:
    """Genera un informe de resumen del rendimiento académico
    de los estudiantes y lo guarda en un archivo de texto.
    Args:
        entry_path (str): Ruta al archivo CSV de entrada.
        output_path (str): Ruta al archivo de texto de salida.
    """
    df = pl.read_csv(entry_path)
    summary = calculate_summary(df)

    summary_line: list[str] = [
        "Resumen del rendimiento académico:\n\n",
        f"- **Total de estudiantes:** {summary['total_students']}\n",
        f"- **Promedio general:** {summary['average_grade']:.2f}\n",
        f"- **Nota mínima:** {summary['minimum_grade']:.2f}\n",
        f"- **Nota máxima:** {summary['maximum_grade']:.2f}\n",
        f"- **Aprobados (%):** {summary['approved_students_rate']:.2f}%\n",
        f"- **Estudiantes aprobados:** {summary['approved_students']}\n",
        f"- **Estudiantes reprobados:** {summary['reproved_students']}\n",
        f"- **Estudiantes destacados:** {summary['outstanding_students']}\n",
        f"- **Índice de asistencia:** {summary['attendance_rate']:.2f}%\n",
    ]
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.writelines(summary_line)


def main():
    generate_summary_report(INPUT_PATH, OUTPUT_CSV_PATH)


if __name__ == "__main__":
    main()
