"""Adapter pattern: make the legacy XML report generator produce JSON."""

import json
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from xml.sax.saxutils import escape


# Legacy reporting system (external library: left unchanged) ----------------
class LegacyReportGenerator:
    def generate_report(self, data: dict) -> str:
        """Returns XML format - old system"""
        xml = "<report>\n"
        for key, value in data.items():
            xml += f"  <{key}>{value}</{key}>\n"
        xml += "</report>"
        return xml


# New analytics dashboard, expects JSON (unchanged) -------------------------
class AnalyticsDashboard:
    def display(self, json_data: str):
        data = json.loads(json_data)
        print("=== Analytics Dashboard ===")
        for key, value in data.items():
            print(f"  {key}: {value}")


# The adapter ---------------------------------------------------------------
class ReportGeneratorInterface(ABC):
    @abstractmethod
    def generate(self, data: dict) -> str:
        """Return the report as a JSON string."""


class LegacyReportAdapter(ReportGeneratorInterface):
    def __init__(self, legacy: LegacyReportGenerator) -> None:
        self._legacy = legacy

    def generate(self, data: dict) -> str:
        # The legacy code does not escape text, so "&" or "<" would break the XML.
        safe_data = {
            key: escape(value) if isinstance(value, str) else value
            for key, value in data.items()
        }
        xml_report = self._legacy.generate_report(safe_data)
        return self._xml_to_json(xml_report)

    @classmethod
    def _xml_to_json(cls, xml_report: str) -> str:
        root = ET.fromstring(xml_report)
        return json.dumps({child.tag: cls._parse(child.text or "") for child in root})

    @staticmethod
    def _parse(text: str) -> int | float | str:
        """XML only holds text: turn numbers back into numbers."""
        try:
            value = json.loads(text)
        except json.JSONDecodeError:
            return text
        return value if type(value) in (int, float) else text


# Client code: depends only on the interface --------------------------------
def show_report(
    data: dict, generator: ReportGeneratorInterface, dashboard: AnalyticsDashboard
) -> None:
    dashboard.display(generator.generate(data))


def main() -> None:
    generator = LegacyReportAdapter(LegacyReportGenerator())
    dashboard = AnalyticsDashboard()
    sales = {"total_sales": 150000, "orders": 1234, "avg_order": 121.55}
    inventory = {"total_items": 5000, "low_stock": 45, "out_of_stock": 12}
    show_report(sales, generator, dashboard)
    show_report(inventory, generator, dashboard)


if __name__ == "__main__":
    main()
