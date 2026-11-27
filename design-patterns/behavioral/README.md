# Behavioral patterns

Statement: <https://courses.dallard.tech/sys_design/behavioral_pattern/>

| Exercise | Code |
|---|---|
| Strategy: report formats | [`report_strategy.py`](report_strategy.py), [`html_strategy.py`](html_strategy.py) |
| Template Method: ETL pipeline | [`etl_pipeline.py`](etl_pipeline.py) |

The statement titles the first exercise "Template Method", but its mission asks for the Strategy pattern, which is what is implemented.

```bash
python3 report_strategy.py
python3 etl_pipeline.py
python3 -m pytest
```

## Strategy

**Problems with the original code**
1. Every new format means editing `generate_report` **and** `save_report` (Open/Closed violated).
2. One class knows every format (Single Responsibility violated).
3. A format cannot be tested on its own.
4. The four branches of `save_report` repeat the same file-writing code.
5. An unknown format returns the text `"Unknown format"`, which can end up unnoticed in the caller's data.

**Solution:** one `FormatStrategy` per format, chosen at runtime. HTML was added in its own file without touching the other classes.

```mermaid
classDiagram
    class ReportGenerator {
        +data: list
        -strategy: FormatStrategy
        +set_strategy(strategy)
        +generate_report() str
        +save_report(filename) Path
    }
    class FormatStrategy {
        <<interface>>
        +extension: str
        +format(data) str
    }
    class PDFFormatStrategy
    class ExcelFormatStrategy
    class CSVFormatStrategy
    class JSONFormatStrategy
    class HTMLFormatStrategy
    ReportGenerator o-- FormatStrategy
    FormatStrategy <|.. PDFFormatStrategy
    FormatStrategy <|.. ExcelFormatStrategy
    FormatStrategy <|.. CSVFormatStrategy
    FormatStrategy <|.. JSONFormatStrategy
    FormatStrategy <|.. HTMLFormatStrategy
```

As in the original, the PDF and Excel outputs are plain text, not real `.pdf` or `.xlsx` files.

## Template Method

**Problems with the original code**
1. Validation is written three times.
2. Load and cleanup are written three times.
3. Adding logging or changing the workflow order means editing three classes.
4. A pipeline can silently skip a step.
5. Cleanup does not run if a step raises an error.

**Solution:** `DataPipeline.run()` defines the workflow once. Subclasses provide `extract` and `transform_record`, and may override the `validate_record` hook. Overriding `run` raises an error. `XMLPipeline` shows that a new source needs only its own parts.

```mermaid
classDiagram
    class DataPipeline {
        <<abstract>>
        +source: str
        +data: list
        +run() str
        +connect()
        +validate()
        +load()
        +cleanup()
        +extract()* list
        +transform_record(record)*
        +validate_record(record)
    }
    class CSVPipeline
    class APIPipeline
    class DatabasePipeline
    class XMLPipeline {
        +validate_record(record)
    }
    DataPipeline <|-- CSVPipeline
    DataPipeline <|-- APIPipeline
    DataPipeline <|-- DatabasePipeline
    DataPipeline <|-- XMLPipeline
```
