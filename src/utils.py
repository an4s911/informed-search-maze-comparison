from pathlib import Path


def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def clear_generated_outputs(results_dir: Path) -> None:
    for output_file in (results_dir / "results.csv", results_dir / "paths.txt"):
        if output_file.exists():
            output_file.unlink()

    figures_dir = results_dir / "figures"
    if figures_dir.exists():
        for figure_file in figures_dir.glob("*.png"):
            figure_file.unlink()


def safe_filename(value: str) -> str:
    return (
        value.lower()
        .replace("*", "star")
        .replace("-", " ")
        .replace("/", " ")
        .replace(" ", "_")
    )
