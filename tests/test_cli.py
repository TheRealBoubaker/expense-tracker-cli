import pytest
from expense_tracker.cli import main


# autouse=True = runs automatically before EVERY test in this file.
# chdir = move into a temp folder, so data/ is created there, not in your project
@pytest.fixture(autouse=True)
def in_tmp_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def test_add_and_list(capsys):
    main(["add", "25", "food", "pizza"])      # same as typing it in the terminal
    main(["list"])
    out = capsys.readouterr().out             # everything that was printed
    assert "pizza" in out
    assert "25.00" in out


def test_budget_alert(capsys):
    main(["budget", "food", "20"])
    main(["add", "25", "food"])
    assert "Budget exceeded" in capsys.readouterr().out


def test_negative_amount_exits_with_error():
    with pytest.raises(SystemExit) as exc:    # main() calls SystemExit(1)
        main(["add", "-5", "food"])
    assert exc.value.code == 1                # exit code 1 = failure


def test_chart_and_export(tmp_path):
    main(["add", "30", "fun"])
    main(["chart", "--output", "c.png"])
    main(["export", "--output", "e.csv"])
    assert (tmp_path / "c.png").exists()      # the files were really created
    assert (tmp_path / "e.csv").exists()