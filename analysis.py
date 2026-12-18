
import json
from pathlib import Path

import numpy as np
import pandas as pd


def load_data(books_file, borrow_file):
    """Load library datasets from CSV files."""

    books = pd.read_csv(books_file)
    borrow_records = pd.read_csv(borrow_file)

    return books, borrow_records


def clean_books(books):
    """Clean missing and duplicate book records."""

    books = books.copy()

    required = ["book_id", "title", "author", "category", "year"]

    if not set(required).issubset(books.columns):
        raise ValueError("Books dataset has missing columns.")

    books["book_id"] = pd.to_numeric(
        books["book_id"], errors="coerce"
    )

    books = books.dropna(subset=["book_id"])

    books["book_id"] = books["book_id"].astype(int)

    books = books.drop_duplicates(
        subset=["book_id"], keep="first"
    )

    for column in ["title", "author", "category"]:
        books[column] = (
            books[column]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
            .replace("", "Unknown")
        )

    books["year"] = pd.to_numeric(
        books["year"], errors="coerce"
    )

    if books["year"].notna().any():
        median_year = books["year"].median()
        books["year"] = books["year"].fillna(median_year)
    else:
        books["year"] = books["year"].fillna(0)

    books["year"] = books["year"].astype(int)

    return books.reset_index(drop=True)


def clean_borrow_records(records):
    """Clean borrowing records."""

    records = records.copy()

    required = [
        "borrow_id", "book_id", "member_id",
        "borrow_date", "return_date", "fine"
    ]

    if not set(required).issubset(records.columns):
        raise ValueError("Borrow dataset has missing columns.")

    records["borrow_id"] = pd.to_numeric(
        records["borrow_id"], errors="coerce"
    )

    records["book_id"] = pd.to_numeric(
        records["book_id"], errors="coerce"
    )

    records = records.dropna(
        subset=["borrow_id", "book_id"]
    )

    records["borrow_id"] = records["borrow_id"].astype(int)
    records["book_id"] = records["book_id"].astype(int)

    records = records.drop_duplicates(
        subset=["borrow_id"], keep="first"
    )

    records["member_id"] = (
        records["member_id"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .replace("", "Unknown")
    )

    records["borrow_date"] = pd.to_datetime(
        records["borrow_date"], errors="coerce"
    )

    records["return_date"] = pd.to_datetime(
        records["return_date"], errors="coerce"
    )

    records["fine"] = pd.to_numeric(
        records["fine"], errors="coerce"
    )

    records["fine"] = records["fine"].replace(
        [np.inf, -np.inf], np.nan
    )

    records["fine"] = records["fine"].fillna(0).clip(lower=0)

    return records.reset_index(drop=True)


def perform_analysis(books, records):
    """Calculate library analytics."""

    if books.empty:
        raise ValueError("Books dataset cannot be empty.")

    if records.empty:
        raise ValueError("Borrow records cannot be empty.")

    total_books = len(books)
    total_borrow_records = len(records)

    pending_records = records["return_date"].isna().sum()

    total_fine = float(records["fine"].sum())

    average_fine = float(records["fine"].mean())

    category_analysis = (
        books.groupby("category")
        .size()
        .reset_index(name="total_books")
        .sort_values("total_books", ascending=False)
    )

    popular_books = (
        records.groupby("book_id")
        .size()
        .reset_index(name="borrow_count")
        .sort_values("borrow_count", ascending=False)
    )

    summary = {
        "total_books": int(total_books),
        "total_borrow_records": int(total_borrow_records),
        "pending_returns": int(pending_records),
        "returned_records": int(
            total_borrow_records - pending_records
        ),
        "total_fine": total_fine,
        "average_fine": average_fine,
        "total_categories": int(books["category"].nunique())
    }

    return summary, category_analysis, popular_books


def generate_reports(
    books, records, summary,
    category_analysis, popular_books, output_dir
):
    """Export cleaned datasets and analytical reports."""

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    books.to_csv(
        output / "cleaned_books.csv", index=False
    )

    records.to_csv(
        output / "cleaned_borrow_records.csv", index=False
    )

    category_analysis.to_csv(
        output / "category_analysis.csv", index=False
    )

    popular_books.to_csv(
        output / "popular_books.csv", index=False
    )

    with open(
        output / "library_summary.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(summary, file, indent=4)

    return True


def run_analysis(books_file, borrow_file, output_dir):
    """Run complete data analysis workflow."""

    books, records = load_data(books_file, borrow_file)

    books = clean_books(books)
    records = clean_borrow_records(records)

    summary, categories, popular = perform_analysis(
        books, records
    )

    generate_reports(
        books,
        records,
        summary,
        categories,
        popular,
        output_dir
    )

    return summary
