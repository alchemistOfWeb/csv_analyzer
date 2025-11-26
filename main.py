import argparse
import csv
import os
from abc import abstractmethod, ABC


DEFAULT_REPORT_GROUP_BY = "position"
DEFAULT_REPORT_AVERAGE_ON = "performance"


def read_csv(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File {file_path} does not exist.")
    with open(file_path, mode='r', newline='') as f:
        reader = csv.reader(f)
        for row in reader:
            yield row
    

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

    tmp_stats:dict[str,dict] = dict()

    for file in files:
        try:
            reader = read_csv(file)
        except FileNotFoundError as e:
            print(e)
            continue
        
        first_row = next(reader, None)
        
        if not(first_row and {average_on, group_by}.issubset(first_row)):
            print(f"Skipping file {file}: '{average_on}' or '{group_by}' columns not found.")
            continue

        average_on_index = first_row.index(average_on)
        group_by_index = first_row.index(group_by)

        for row in reader:
            stat = tmp_stats.get(
                row[group_by_index], {"sum": 0, "count": 0})
            
            stat["sum"] += float(row[average_on_index])
            stat["count"] += 1
            tmp_stats[row[group_by_index]] = stat

    # generate report file:
    with open(report, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([group_by, "average_performance"])
        for position, stats in tmp_stats.items():
            average_performance = round(stats["sum"] / stats["count"], 2)
            writer.writerow([position, average_performance])
            



if __name__ == "__main__":
    make_report(*parse_args())
