import json

import pytest

import etl_pipeline as etl
import report_strategy as rs
from html_strategy import HTMLFormatStrategy

DATA = [{"name": "Q1", "value": 10}]


@pytest.mark.parametrize(
    "strategy, expected",
    [
        (rs.PDFFormatStrategy(), "| Q1"),
        (rs.ExcelFormatStrategy(), "Q1\t10"),
        (rs.CSVFormatStrategy(), "name,value\nQ1,10\n"),
        (HTMLFormatStrategy(), "<td>Q1</td><td>10</td>"),
    ],
)
def test_each_format(strategy, expected):
    assert expected in strategy.format(DATA)


def test_switch_strategy_at_runtime():
    generator = rs.ReportGenerator(DATA, rs.CSVFormatStrategy())
    assert generator.generate_report().startswith("name,value")
    generator.set_strategy(rs.JSONFormatStrategy())
    assert json.loads(generator.generate_report()) == DATA


def test_save_uses_strategy_extension(tmp_path):
    generator = rs.ReportGenerator(DATA, rs.CSVFormatStrategy())
    path = generator.save_report(tmp_path / "report")
    assert path.name == "report.csv"
    assert path.read_text() == "name,value\nQ1,10\n"


def test_no_strategy():
    with pytest.raises(RuntimeError):
        rs.ReportGenerator(DATA).generate_report()


def test_html_is_escaped():
    html = HTMLFormatStrategy().format([{"name": "<b>", "value": 1}])
    assert "&lt;b&gt;" in html


@pytest.mark.parametrize(
    "cls", [etl.CSVPipeline, etl.APIPipeline, etl.DatabasePipeline, etl.XMLPipeline]
)
def test_pipeline_runs_and_cleans_up(cls):
    pipeline = cls("source", delay=0)
    assert pipeline.run() == f"{cls.label} Pipeline finished"
    assert pipeline.data is None


def test_steps_run_in_order(capsys):
    etl.CSVPipeline("x", delay=0).run()
    out = capsys.readouterr().out
    steps = [
        "Connecting",
        "Extracting",
        "Transforming",
        "Validating",
        "Loading",
        "Cleaning",
    ]
    positions = [out.index(step) for step in steps]
    assert positions == sorted(positions)


def test_invalid_data_is_not_loaded_but_cleanup_runs(capsys):
    class BrokenPipeline(etl.CSVPipeline):
        required_fields = ("missing",)

    pipeline = BrokenPipeline("x", delay=0)
    with pytest.raises(ValueError):
        pipeline.run()
    out = capsys.readouterr().out
    assert "Loading" not in out and "Cleanup complete" in out
    assert pipeline.data is None


def test_run_cannot_be_overridden():
    with pytest.raises(TypeError):

        class Cheater(etl.CSVPipeline):
            def run(self):
                return "skipped everything"


def test_missing_steps_cannot_be_instantiated():
    class Incomplete(etl.DataPipeline):
        pass

    with pytest.raises(TypeError):
        Incomplete("x")
