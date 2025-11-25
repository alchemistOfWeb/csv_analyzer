import argparse


parser = argparse.ArgumentParser(description="A simple command-line tool.")
parser.add_argument("--files", nargs="+", help="List of file paths", required=True)
parser.add_argument(
    "--report", type=str, 
    help="The file path to save the report", 
    default="performance")

if __name__ == "__main__":
    args = parser.parse_args()
    print(args.files, args.report)
