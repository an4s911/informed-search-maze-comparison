import os
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parent
    os.environ.setdefault("MPLCONFIGDIR", str(project_root / "results" / ".matplotlib"))

    from src.experiments import run_experiments
    from src.utils import clear_generated_outputs
    from src.visualization import save_comparison_charts, save_solution_images

    mazes_dir = project_root / "mazes"
    results_dir = project_root / "results"
    figures_dir = results_dir / "figures"

    clear_generated_outputs(results_dir)
    records = run_experiments(mazes_dir, results_dir)
    save_solution_images(records, figures_dir)
    save_comparison_charts(records, figures_dir)

    print()
    print(f"Results saved to: {results_dir / 'results.csv'}")
    print(f"Path coordinates saved to: {results_dir / 'paths.txt'}")
    print(f"Figures saved to: {figures_dir}")


if __name__ == "__main__":
    main()
