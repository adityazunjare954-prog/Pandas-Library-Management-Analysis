
import json
from pathlib import Path

from src.analysis import run_analysis


BASE_DIR = Path(__file__).resolve().parent

with open(
    BASE_DIR / "config" / "settings.json",
    encoding="utf-8"
) as file:
    settings = json.load(file)


def main():
    books_file = BASE_DIR / settings["books_file"]
    borrow_file = BASE_DIR / settings["borrow_file"]
    output_dir = BASE_DIR / settings["report_directory"]

    try:
        summary = run_analysis(
            books_file,
            borrow_file,
            output_dir
        )

        print("\n===== LIBRARY DATA ANALYSIS =====")

        for key, value in summary.items():
            print(f"{key}: {value}")

        print("\nAnalysis completed successfully!")
        print("Reports saved in:", output_dir)

    except (ValueError, FileNotFoundError, OSError) as error:
        print("Analysis Error:", error)


if __name__ == "__main__":
    main()
