"""Strategy pattern: one interchangeable class per report format."""

import json
from abc import ABC, abstractmethod
from pathlib import Path


class FormatStrategy(ABC):
    extension: str  # file extension used when saving

    @abstractmethod
    def format(self, data: list[dict]) -> str:
        """Render the data as a report."""


class PDFFormatStrategy(FormatStrategy):
    """Text layout imitating a PDF, as in the original code."""

    extension = ".pdf"

    def format(self, data: list[dict]) -> str:
        separator = "=" * 50
        rows = [f"| {item['name']:20} | {item['value']:10} |" for item in data]
        return "\n".join(
            ["PDF REPORT", separator, *rows, separator, "End of PDF Report"]
        )


class ExcelFormatStrategy(FormatStrategy):
    """Tab-separated text imitating a spreadsheet, as in the original code."""

    extension = ".xlsx"

    def format(self, data: list[dict]) -> str:
        separator = "-" * 50
        rows = [f"{item['name']}\t{item['value']}" for item in data]
        lines = ["EXCEL REPORT", separator, "Name\tValue", *rows, separator]
        return "\n".join(lines) + "\n"


class CSVFormatStrategy(FormatStrategy):
    extension = ".csv"

    def format(self, data: list[dict]) -> str:
        rows = [f"{item['name']},{item['value']}" for item in data]
        return "\n".join(["name,value", *rows]) + "\n"


class JSONFormatStrategy(FormatStrategy):
    extension = ".json"

    def format(self, data: list[dict]) -> str:
        return json.dumps(data, indent=2)


class ReportGenerator:
    """Context: holds the data and delegates formatting to a strategy."""

    def __init__(
        self, data: list[dict], strategy: FormatStrategy | None = None
    ) -> None:
        self.data = data
        self._strategy = strategy

    def set_strategy(self, strategy: FormatStrategy) -> None:
        self._strategy = strategy

    def _current_strategy(self) -> FormatStrategy:
        if self._strategy is None:
            raise RuntimeError("call set_strategy() first")
        return self._strategy

    def generate_report(self) -> str:
        return self._current_strategy().format(self.data)

    def save_report(self, filename: str | Path) -> Path:
        path = Path(f"{filename}{self._current_strategy().extension}")
        path.write_text(self.generate_report(), encoding="utf-8")
        return path


SALES = [
    {"name": "Sales Q1", "value": 15000},
    {"name": "Sales Q2", "value": 18000},
    {"name": "Sales Q3", "value": 22000},
    {"name": "Sales Q4", "value": 25000},
]


def main() -> None:
    # Imported here: the HTML format is an add-on that this module does not need.
    from html_strategy import HTMLFormatStrategy

    generator = ReportGenerator(SALES)
    for strategy in (
        PDFFormatStrategy(),
        CSVFormatStrategy(),
        JSONFormatStrategy(),
        HTMLFormatStrategy(),
    ):
        generator.set_strategy(strategy)
        print(generator.generate_report())
        print("\n" + "=" * 60 + "\n")

    generator.set_strategy(CSVFormatStrategy())
    print(f"Saved {generator.save_report('sales_report')}")


if __name__ == "__main__":
    main()
