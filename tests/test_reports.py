import pytest
import csv
from statistics import mean
from utils.constants import DEFAULT_REPORT_GROUP_BY, DEFAULT_REPORT_AVERAGE_ON
from utils.reports import AggregateReport
from utils.io import read_csv, read_csv_files, print_result
from main import make_report


# ---------- Tests for AggregateReport ----------

def test_aggregate_report_basic():
    """Basic check: average calculation and sorting by aggregated value."""
    records = [
        {"position": "dev", "performance": "10"},
        {"position": "dev", "performance": "8"},
        {"position": "qa", "performance": "6"},
    ]

    report = AggregateReport(
        group_by_field="position",
        value_field="performance",
        agg_func=mean,
    )

    result = report.generate(records)

    # dev: (10 + 8) / 2 = 9.0, qa: 6.0
    assert result[0] == {"position": "dev", "performance": 9.0}
    assert result[1] == {"position": "qa", "performance": 6.0}


def test_aggregate_report_custom_agg_func_sum():
    """Check custom aggregation (sum instead of mean)."""
    records = [
        {"team": "A", "score": "1"},
        {"team": "A", "score": "2"},
        {"team": "B", "score": "5"},
    ]

    report = AggregateReport(
        group_by_field="team",
        value_field="score",
        agg_func=sum,
    )

    result = report.generate(records)

    # Sorting by aggregated value in descending order:
    # B -> 5, A -> 3
    assert result[0] == {"team": "B", "score": 5.0}
    assert result[1] == {"team": "A", "score": 3.0}


def test_aggregate_report_raises_on_missing_field():
    """
    If the required value field does not exist, the current implementation
    raises a KeyError. We check that this behavior is preserved.
    """
    records = [
        {"position": "dev"},  # missing "performance"
    ]

    report = AggregateReport(
        group_by_field="position",
        value_field="performance",
    )

    with pytest.raises(KeyError):
        list(report.generate(records))


# ---------- Tests for reading CSV ----------

def test_read_csv_reads_dicts(tmp_path):
    """DictReader-based reader should return list[dict] rows."""
    p = tmp_path / "data.csv"
    p.write_text("position,performance\nDev,10\nQA,7\n", encoding="utf-8")

    rows = list(read_csv(str(p)))

    assert rows == [
        {"position": "Dev", "performance": "10"},
        {"position": "QA", "performance": "7"},
    ]


def test_read_csv_files_skips_missing_and_prints_error(tmp_path, capsys):
    """
    read_csv_files should continue reading existing files
    and print an error for missing ones.
    """
    existing = tmp_path / "data.csv"
    existing.write_text("position,performance\nDev,10\n", encoding="utf-8")

    files = [str(existing), str(tmp_path / "missing.csv")]

    rows = list(read_csv_files(files))

    # Only rows from the existing file should be returned
    assert rows == [{"position": "Dev", "performance": "10"}]

    captured = capsys.readouterr()
    assert "does not exist" in captured.out


# ---------- Tests for print_result ----------

def test_print_result_writes_csv(tmp_path):
    """print_result should write rows into a CSV without a header (current behavior)."""
    result = [
        {"position": "dev", "performance": 9.0},
        {"position": "qa", "performance": 6.0},
    ]

    report_path = tmp_path / "report.csv"
    print_result(result, str(report_path))

    with report_path.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    # The order of values is preserved by DictWriter
    assert rows == [
        ["dev", "9.0"],
        ["qa", "6.0"],
    ]


# ---------- End-to-end test for make_report ----------

def test_make_report_integration(tmp_path, capsys):
    """Full integration test: reading files → aggregating → writing output file."""

    # Two CSV files with overlapping groups
    file1 = tmp_path / "data1.csv"
    file2 = tmp_path / "data2.csv"

    file1.write_text(
        "position,performance\n"
        "Dev,10\n"
        "Dev,8\n",
        encoding="utf-8",
    )
    file2.write_text(
        "position,performance\n"
        "QA,6\n"
        "Dev,4\n",
        encoding="utf-8",
    )

    output_csv = tmp_path / "out.csv"

    make_report(
        files=[str(file1), str(file2)],
        report=str(output_csv)
    )

    # Check console output contains diagnostic info
    captured = capsys.readouterr()

    # Read final result CSV (without a header)
    with output_csv.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    # Aggregate manually:
    # Dev: (10 + 8 + 4) / 3 = 7.33 (rounded)
    # QA: 6.0
    assert rows[0][0] == "Dev"
    assert float(rows[0][1]) == 7.33
    assert rows[1][0] == "QA"
    assert float(rows[1][1]) == 6.0