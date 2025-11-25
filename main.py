import argparse
import csv
import os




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
        default="performance")
    args = parser.parse_args()
    return args.files, args.report


def make_report(files, report):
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
        
        if not(first_row and {"performance", "position"}.issubset(first_row)):
            print(f"Skipping file {file}: 'performance' or 'position' columns not found.")
            continue

        performance_index = first_row.index("performance")
        position_index = first_row.index("position")

        for row in reader:
            stat = tmp_stats.get(
                row[position_index], {"sum": 0, "count": 0})
            
            stat["sum"] += float(row[performance_index])
            stat["count"] += 1
            tmp_stats[row[position_index]] = stat

    # generate report file:
    with open(report, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["position", "average_performance"])
        for position, stats in tmp_stats.items():
            average_performance = round(stats["sum"] / stats["count"], 2)
            writer.writerow([position, average_performance])
            



if __name__ == "__main__":
    make_report(*parse_args())
