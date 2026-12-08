import json
import subprocess
import sys
from pathlib import Path

from wifizone.cli import main

ROOT = Path(__file__).resolve().parent.parent


def test_rank_space_separated(capsys):
    assert main(["rank", "-45", "-50", "-50", "-60", "-70", "-70", "-80"]) == 0
    out = capsys.readouterr().out
    assert "Strongest: signal_1 (-45 dBm)" in out
    assert "Weakest:   signal_7 (-80 dBm)" in out


def test_rank_comma_string_starting_with_minus(capsys):
    assert main(["rank", "-50,-50,-60,-70,-70,-80,-80"]) == 0
    out = capsys.readouterr().out
    assert "Strongest: signal_1 (-50 dBm)  [tie with signal_2; lowest number wins]" in out
    assert "Weakest:   signal_6 (-80 dBm)  [tie with signal_7; lowest number wins]" in out


def test_rank_json(capsys):
    assert main(["rank", "--json", "-50", "-60", "-70", "-80", "-90", "-40", "-30"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["strongest"] == {"signal": "signal_7", "value": -30, "tied_with": []}
    assert data["weakest"]["signal"] == "signal_5"


def test_rank_malformed_input_is_actionable(capsys):
    assert main(["rank", "-45,abc,-121"]) == 1
    err = capsys.readouterr().err
    assert "error: expected 7 readings, got 3" in err
    assert "hint: give exactly 7 whole numbers" in err


def test_rank_reports_every_problem(capsys):
    assert main(["rank", "-45,,abc,-121,1,-5.5,-60"]) == 1
    err = capsys.readouterr().err
    assert err.count("error:") == 5


def test_report_text_on_mixed_file(capsys, fx):
    assert main(["report", str(fx("mixed.csv"))]) == 0
    out = capsys.readouterr().out
    assert "Rows rejected: 5" in out
    assert "line 7: signal_1: -150 is out of range [-120, 0] dBm; signal_7: 5 is out of range [-120, 0] dBm" in out


def test_report_json_is_valid(capsys, fx):
    assert main(["report", str(fx("valid.csv")), "--format", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["rows_accepted"] == 4
    assert data["signals"][0]["mean"] == -53.0


def test_report_strict_fails_on_rejections(fx):
    assert main(["report", str(fx("mixed.csv")), "--strict"]) == 1
    assert main(["report", str(fx("valid.csv")), "--strict"]) == 0


def test_report_file_errors_exit_1(capsys, fx):
    assert main(["report", str(fx("empty.csv"))]) == 1
    assert "error: empty.csv: file is empty" in capsys.readouterr().err
    assert main(["report", "missing.csv"]) == 1


def test_report_output_file(tmp_path, fx):
    target = tmp_path / "out.txt"
    assert main(["report", str(fx("valid.csv")), "--output", str(target)]) == 0
    assert "Rows accepted: 4" in target.read_text(encoding="utf-8")


def test_python_dash_m_entry_point():
    result = subprocess.run(
        [sys.executable, "-m", "wifizone", "rank", "-50,-60,-70,-80,-90,-40,-30"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert "Strongest: signal_7 (-30 dBm)" in result.stdout
