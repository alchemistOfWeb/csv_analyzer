import argparse
import csv
import os

from .constants import DEFAULT_REPORT_AVERAGE_ON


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
        
def print_result(result: list[dict], reportpath: str): 
    with open(reportpath, mode='w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=result[0].keys())
        for row in result:
            writer.writerow(row)

def parse_args():
    parser = argparse.ArgumentParser(description="A simple command-line tool.")
    parser.add_argument("--files", nargs="+", help="List of file paths", required=True)
    parser.add_argument(
        "--report", type=str, 
        help="The file path to save the report", 
        default=DEFAULT_REPORT_AVERAGE_ON + "_report.csv")
    args = parser.parse_args()
    return args.files, args.report
