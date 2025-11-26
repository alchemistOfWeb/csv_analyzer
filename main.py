from statistics import mean
from utils.io import read_csv_files, print_result, parse_args
from utils.reports import AggregateReport
from utils.constants import DEFAULT_REPORT_GROUP_BY, DEFAULT_REPORT_AVERAGE_ON


def make_report(files, report):
    print(f"Report will be saved to: {report}")

    agg_report = AggregateReport(
        group_by_field=DEFAULT_REPORT_GROUP_BY, 
        value_field=DEFAULT_REPORT_AVERAGE_ON, 
        agg_func=mean
    )
    result = agg_report.generate(read_csv_files(files))
    print_result(result, report)
    

if __name__ == "__main__":
    make_report(*parse_args())
