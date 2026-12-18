
import json
import pandas as pd
import pytest

from src.analysis import (
    load_data,
    clean_books,
    clean_borrow_records,
    perform_analysis,
    generate_reports,
    run_analysis
)


def test_load_data(tmp_path):
    books = pd.DataFrame({
        "book_id": [1],
        "title": ["Python"],
        "author": ["John"],
        "category": ["Programming"],
        "year": [2020]
    })

    records = pd.DataFrame({
        "borrow_id": [101],
        "book_id": [1],
        "member_id": ["M001"],
        "borrow_date": ["2026-01-01"],
        "return_date": ["2026-01-10"],
        "fine": [0]
    })

    books_path = tmp_path / "books.csv"
    records_path = tmp_path / "records.csv"

    books.to_csv(books_path, index=False)
    records.to_csv(records_path, index=False)

    loaded_books, loaded_records = load_data(
        books_path, records_path
    )

    assert len(loaded_books) == 1
    assert len(loaded_records) == 1


def test_clean_books(sample_books):
    result = clean_books(sample_books)

    assert len(result) == 3
    assert result["book_id"].is_unique
    assert result["title"].isna().sum() == 0
    assert result["author"].isna().sum() == 0
    assert result["year"].isna().sum() == 0


def test_clean_books_missing_columns():
    data = pd.DataFrame({"book_id": [1]})

    with pytest.raises(ValueError):
        clean_books(data)


def test_clean_books_empty_year():
    data = pd.DataFrame({
        "book_id": [1],
        "title": ["Python"],
        "author": ["John"],
        "category": ["AI"],
        "year": [None]
    })

    result = clean_books(data)

    assert result["year"].iloc[0] == 0


def test_clean_books_invalid_id():
    data = pd.DataFrame({
        "book_id": ["invalid", 2],
        "title": ["Bad", "Good"],
        "author": ["A", "B"],
        "category": ["AI", "Science"],
        "year": [2020, 2021]
    })

    result = clean_books(data)

    assert len(result) == 1
    assert result["book_id"].iloc[0] == 2


def test_clean_borrow_records(sample_records):
    result = clean_borrow_records(sample_records)

    assert len(result) == 3
    assert result["borrow_id"].is_unique
    assert result["fine"].isna().sum() == 0


def test_clean_borrow_missing_columns():
    data = pd.DataFrame({"borrow_id": [1]})

    with pytest.raises(ValueError):
        clean_borrow_records(data)


def test_clean_borrow_invalid_ids():
    data = pd.DataFrame({
        "borrow_id": ["bad", 2],
        "book_id": [1, 2],
        "member_id": ["M1", "M2"],
        "borrow_date": ["2026-01-01", "2026-01-02"],
        "return_date": [None, None],
        "fine": [0, 5]
    })

    result = clean_borrow_records(data)

    assert len(result) == 1


def test_clean_borrow_duplicate_records():
    data = pd.DataFrame({
        "borrow_id": [101, 101],
        "book_id": [1, 1],
        "member_id": ["M1", "M1"],
        "borrow_date": ["2026-01-01", "2026-01-01"],
        "return_date": [None, None],
        "fine": [0, 0]
    })

    result = clean_borrow_records(data)

    assert len(result) == 1


def test_clean_borrow_fine_handling():
    data = pd.DataFrame({
        "borrow_id": [101, 102, 103],
        "book_id": [1, 2, 3],
        "member_id": ["M1", "M2", "M3"],
        "borrow_date": ["2026-01-01"] * 3,
        "return_date": [None] * 3,
        "fine": [-10, "invalid", float("inf")]
    })

    result = clean_borrow_records(data)

    assert result["fine"].tolist() == [0, 0, 0]


def test_clean_borrow_missing_member(sample_records):
    result = clean_borrow_records(sample_records)

    assert result["member_id"].isna().sum() == 0
    assert "Unknown" in result["member_id"].values


def test_perform_analysis(sample_books, sample_records):
    books = clean_books(sample_books)
    records = clean_borrow_records(sample_records)

    summary, categories, popular = perform_analysis(
        books, records
    )

    assert summary["total_books"] == 3
    assert summary["total_borrow_records"] == 3
    assert summary["pending_returns"] == 1
    assert summary["returned_records"] == 2
    assert summary["total_fine"] == 10
    assert summary["total_categories"] == 2
    assert not categories.empty
    assert not popular.empty


def test_analysis_empty_books(sample_records):
    with pytest.raises(ValueError):
        perform_analysis(
            pd.DataFrame(), sample_records
        )


def test_analysis_empty_records(sample_books):
    books = clean_books(sample_books)

    with pytest.raises(ValueError):
        perform_analysis(books, pd.DataFrame())


def test_generate_reports(
    sample_books, sample_records, tmp_path
):
    books = clean_books(sample_books)
    records = clean_borrow_records(sample_records)

    summary, categories, popular = perform_analysis(
        books, records
    )

    result = generate_reports(
        books, records, summary,
        categories, popular, tmp_path
    )

    assert result is True
    assert (tmp_path / "cleaned_books.csv").exists()
    assert (tmp_path / "cleaned_borrow_records.csv").exists()
    assert (tmp_path / "category_analysis.csv").exists()
    assert (tmp_path / "popular_books.csv").exists()
    assert (tmp_path / "library_summary.json").exists()

    with open(
        tmp_path / "library_summary.json",
        encoding="utf-8"
    ) as file:
        saved = json.load(file)

    assert saved["total_books"] == 3


def test_run_analysis(tmp_path):
    books = pd.DataFrame({
        "book_id": [1, 2],
        "title": ["Python", "Java"],
        "author": ["John", "David"],
        "category": ["AI", "Programming"],
        "year": [2020, 2021]
    })

    records = pd.DataFrame({
        "borrow_id": [101, 102],
        "book_id": [1, 2],
        "member_id": ["M1", "M2"],
        "borrow_date": ["2026-01-01", "2026-01-02"],
        "return_date": [None, "2026-01-10"],
        "fine": [5, 0]
    })

    books_path = tmp_path / "books.csv"
    records_path = tmp_path / "records.csv"

    books.to_csv(books_path, index=False)
    records.to_csv(records_path, index=False)

    summary = run_analysis(
        books_path,
        records_path,
        tmp_path / "reports"
    )

    assert summary["total_books"] == 2
    assert (tmp_path / "reports" / "library_summary.json").exists()


def test_run_analysis_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        run_analysis(
            tmp_path / "missing.csv",
            tmp_path / "records.csv",
            tmp_path / "reports"
        )
