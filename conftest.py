
import pytest
import pandas as pd


@pytest.fixture
def sample_books():
    return pd.DataFrame({
        "book_id": [1, 2, 2, 3],
        "title": ["Python", "Java", "Java", None],
        "author": ["John", "David", "David", None],
        "category": ["Programming", "Programming",
                     "Programming", "AI"],
        "year": [2020, 2021, 2021, None]
    })


@pytest.fixture
def sample_records():
    return pd.DataFrame({
        "borrow_id": [101, 102, 103],
        "book_id": [1, 2, 3],
        "member_id": ["M001", "M002", None],
        "borrow_date": [
            "2026-01-01", "2026-01-02", "2026-01-03"
        ],
        "return_date": [
            "2026-01-10", None, "2026-01-15"
        ],
        "fine": [0, 10, None]
    })
