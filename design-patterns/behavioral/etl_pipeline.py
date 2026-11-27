"""Template Method pattern: one ETL workflow, several data sources."""

import time
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from typing import final


class DataPipeline(ABC):
    label: str  # e.g. "Database"
    source_kind: str  # wording used in "Connecting to ..."
    data_kind: str  # wording used in "Extracting data from ..."
    required_fields: tuple[str, ...]

    def __init__(self, source: str, delay: float = 0.5) -> None:
        self.source = source
        self.delay = delay  # simulated network latency, in seconds
        self.data: list[dict] | None = None

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        if "run" in cls.__dict__:
            raise TypeError("run() is the template method and cannot be overridden")

    # Template method ------------------------------------------------------
    @final
    def run(self) -> str:
        self.connect()
        try:
            self.data = self._extract_step()
            self._transform_step()
            self.validate()
            self.load()
        finally:
            self.cleanup()  # runs even if a step fails
        return f"{self.label} Pipeline finished"

    # Common steps ---------------------------------------------------------
    def connect(self) -> None:
        print(f"Connecting to {self.source_kind}: {self.source}")
        time.sleep(self.delay)
        print(f"{self.label} connection established")

    def _extract_step(self) -> list[dict]:
        print(f"Extracting data from {self.data_kind}...")
        records = self.extract()
        print(f"Extracted {len(records)} records")
        return records

    def _transform_step(self) -> None:
        print(f"Transforming {self.data_kind} data...")
        for record in self.data:
            self.transform_record(record)
        print("Transformation complete")

    def validate(self) -> None:
        print("Validating data...")
        for record in self.data:
            if any(field not in record for field in self.required_fields):
                raise ValueError("Invalid record structure")
            self.validate_record(record)
        print("Validation passed")

    def load(self) -> None:
        print("Loading data to destination...")
        time.sleep(self.delay)
        print(f"Loaded {len(self.data)} records successfully")

    def cleanup(self) -> None:
        print("Cleaning up resources...")
        self.data = None
        print("Cleanup complete")

    # Steps every subclass must provide ------------------------------------
    @abstractmethod
    def extract(self) -> list[dict]:
        """Read the records from the source."""

    @abstractmethod
    def transform_record(self, record: dict) -> None:
        """Transform one record in place."""

    # Hook: optional -------------------------------------------------------
    def validate_record(self, record: dict) -> None:
        """Extra source-specific checks. Does nothing by default."""


class CSVPipeline(DataPipeline):
    label = "CSV"
    source_kind = "CSV file"
    data_kind = "CSV"
    required_fields = ("id", "name")

    def extract(self) -> list[dict]:
        return [
            {"id": 1, "name": "Alice", "age": 30},
            {"id": 2, "name": "Bob", "age": 25},
        ]

    def transform_record(self, record: dict) -> None:
        record["age"] = int(record["age"])
        record["name"] = record["name"].upper()


class APIPipeline(DataPipeline):
    label = "API"
    source_kind = "API"
    data_kind = "API"
    required_fields = ("user_id", "username")

    def extract(self) -> list[dict]:
        return [
            {"user_id": 101, "username": "charlie", "score": 85},
            {"user_id": 102, "username": "diana", "score": 92},
        ]

    def transform_record(self, record: dict) -> None:
        record["score"] = int(record["score"])
        record["username"] = record["username"].lower()
        record["grade"] = "A" if record["score"] >= 90 else "B"


class DatabasePipeline(DataPipeline):
    label = "Database"
    source_kind = "database"
    data_kind = "database"
    required_fields = ("product_id", "price")

    def extract(self) -> list[dict]:
        return [
            {"product_id": 501, "product_name": "Laptop", "price": 1200},
            {"product_id": 502, "product_name": "Mouse", "price": 25},
        ]

    def transform_record(self, record: dict) -> None:
        record["price"] = float(record["price"])
        record["product_name"] = record["product_name"].title()
        record["tax"] = record["price"] * 0.2


class XMLPipeline(DataPipeline):
    label = "XML"
    source_kind = "XML file"
    data_kind = "XML"
    required_fields = ("order_id", "total")

    # Stands in for the content of the source file.
    SAMPLE = (
        "<orders>"
        '<order id="9001"><customer> alice </customer><total>250.50</total></order>'
        '<order id="9002"><customer> bob </customer><total>99.90</total></order>'
        "</orders>"
    )

    def extract(self) -> list[dict]:
        return [
            {
                "order_id": order.get("id"),
                "customer": order.findtext("customer"),
                "total": order.findtext("total"),
            }
            for order in ET.fromstring(self.SAMPLE)
        ]

    def transform_record(self, record: dict) -> None:
        record["order_id"] = int(record["order_id"])
        record["customer"] = record["customer"].strip().title()
        record["total"] = float(record["total"])

    def validate_record(self, record: dict) -> None:
        if record["total"] < 0:
            raise ValueError("Order total cannot be negative")


def main() -> None:
    pipelines = [
        CSVPipeline("data/users.csv"),
        APIPipeline("https://api.example.com/users"),
        DatabasePipeline("postgresql://localhost/mydb"),
        XMLPipeline("data/orders.xml"),
    ]
    for pipeline in pipelines:
        print(f"RUNNING {pipeline.label.upper()} PIPELINE")
        print("=" * 70)
        print(f"\n{pipeline.run()}\n")


if __name__ == "__main__":
    main()
