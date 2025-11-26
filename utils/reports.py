from abc import abstractmethod, ABC
from typing import Iterable
from collections import defaultdict
from operator import itemgetter
from statistics import mean
from .constants import DEFAULT_REPORT_GROUP_BY, DEFAULT_REPORT_AVERAGE_ON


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

    def generate(self, records: Iterable[dict]) -> list[dict]:
        values_by_key: dict[str, list[float]] = defaultdict(list)

        for row in records:
            values_by_key[row[self.group_by_field]].append(float(row[self.value_field]))

        result_dict: dict[str, float] = dict()
        for kye, values in values_by_key.items():
            result_dict[kye] = round(self.agg_func(values), 2)
        
        result = sorted(result_dict.items(), key=itemgetter(1), reverse=True)
        return [{self.group_by_field: k, self.value_field: v} for k, v in result]

