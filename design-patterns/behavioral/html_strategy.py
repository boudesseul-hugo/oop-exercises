"""A new format added without modifying any existing class (Open/Closed)."""

from html import escape

from report_strategy import FormatStrategy


class HTMLFormatStrategy(FormatStrategy):
    extension = ".html"

    def format(self, data: list[dict]) -> str:
        rows = [
            f"  <tr><td>{escape(str(item['name']))}</td>"
            f"<td>{escape(str(item['value']))}</td></tr>"
            for item in data
        ]
        return "\n".join(
            ["<table>", "  <tr><th>Name</th><th>Value</th></tr>", *rows, "</table>"]
        )
