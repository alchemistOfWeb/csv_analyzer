import argparse
import csv
import os
from abc import abstractmethod, ABC
from typing import Iterable
from statistics import mean
from collections import defaultdict
from operator import itemgetter

DEFAULT_REPORT_GROUP_BY = "position"
DEFAULT_REPORT_AVERAGE_ON = "performance"


class BaseReport(ABC):
    @abstractmethod
    def generate(self, records: Iterable[dict]) -> tuple[list[str], list[list]]:
        """takes records, returns (headers, rows)."""
        pass


class AggregateReport(BaseReport):
    def __init__(
        self,
        group_by_field: str = DEFAULT_REPORT_GROUP_BY,
        value_field: str = DEFAULT_REPORT_AVERAGE_ON,
        agg_func=mean
    ):
        self.group_by_field = group_by_field
        self.value_field = value_field
        self.agg_func = agg_func

    def generate(self, records: Iterable[dict]) -> list[tuple]:
        values_by_key: dict[str, list[float]] = defaultdict(list)

        for row in records:
            values_by_key[row[self.group_by_field]].append(float(row[self.value_field]))

        result_dict: dict[str, float] = dict()
        for kye, values in values_by_key.items():
            result_dict[kye] = round(self.agg_func(values), 2)
        
        return sorted(result_dict.items(), key=itemgetter(1), reverse=True)
        


def read_csv(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File {file_path} does not exist.")
    with open(file_path, mode='r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row

def read_csv_files(file_paths):
    for file_path in file_paths:
        try:
            yield from read_csv(file_path)
        except FileNotFoundError as e:
            print(e)
            continue
        
    

def parse_args():
    parser = argparse.ArgumentParser(description="A simple command-line tool.")
    parser.add_argument("--files", nargs="+", help="List of file paths", required=True)
    parser.add_argument(
        "--report", type=str, 
        help="The file path to save the report", 
        default=DEFAULT_REPORT_AVERAGE_ON + "_report.csv")
    args = parser.parse_args()
    return args.files, args.report


def make_report(files, 
                report, 
                group_by=DEFAULT_REPORT_GROUP_BY, 
                average_on=DEFAULT_REPORT_AVERAGE_ON):
    print(f"Generating report for files: {files}")
    print(f"Report will be saved to: {report}")

    agg_report = AggregateReport(group_by_field=group_by, value_field=average_on)
    result = agg_report.generate(read_csv_files(files))

    # generate report file:
    with open(report, mode='w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[group_by, f"average_{average_on}"])
        avg_fieldname = f"average_{average_on}"
        for position, value in result:
            writer.writerow({group_by: position, avg_fieldname: value})
            

if __name__ == "__main__":
    make_report(*parse_args())
