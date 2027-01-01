from pathlib import Path

from ai_daily_radar.cli import main
from ai_daily_radar.models import RepoItem, RadarReport
from ai_daily_radar.trends import save_snapshot


def test_run_sample_saves_report_and_snapshot(tmp_path: Path, capsys) -> None:
    output_dir = tmp_path / "out"
    snapshot_dir = tmp_path / "snapshots"

    result = main(
        [
            "run",
            "--sample",
            "--output-dir",
            str(output_dir),
            "--snapshot-dir",
            str(snapshot_dir),
        ]
    )
    captured = capsys.readouterr()

    assert result == 0
    assert (output_dir / "report.json").exists()
    assert (output_dir / "report.md").exists()
    assert list(snapshot_dir.glob("snapshot-*.json"))
    assert "Snapshot:" in captured.out


def test_trend_command_compares_explicit_snapshots(tmp_path: Path, capsys) -> None:
    previous = RadarReport(
        generated_at="2027-01-01T08:00:00+00:00",
        news=[],
        repos=[RepoItem(full_name="owner/a", url="https://github.com/owner/a", stars=100)],
    )
    current = RadarReport(
        generated_at="2027-01-02T08:00:00+00:00",
        news=[],
        repos=[RepoItem(full_name="owner/a", url="https://github.com/owner/a", stars=120)],
    )
    previous_path = save_snapshot(previous, tmp_path / "snapshots")
    current_path = save_snapshot(current, tmp_path / "snapshots")

    result = main(
        [
            "trend",
            "--current",
            str(current_path),
            "--previous",
            str(previous_path),
        ]
    )
    captured = capsys.readouterr()

    assert result == 0
    assert "100 → 120 (+20)" in captured.out
