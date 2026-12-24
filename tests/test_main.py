from pathlib import Path

import pytest

import main


@pytest.mark.parametrize("value", [
    r"C:\דוחות\a b.pdf",
    r'"C:\דוחות\a b.pdf"',
    "file:///C:/%D7%93%D7%95%D7%97%D7%95%D7%AA/a%20b.pdf",
    r"file:\C:\%D7%93%D7%95%D7%97%D7%95%D7%AA\a%20b.pdf",
])
def test_to_path_accepts_paths_and_browser_urls(value):
    assert main.to_path(value) == Path(r"C:\דוחות\a b.pdf")


@pytest.mark.parametrize("flags, opened", [([], 1), (["--no-open"], 0)])
def test_saves_to_output_dir_and_opens(tmp_path, monkeypatch, flags, opened):
    calls = []
    monkeypatch.setattr(main, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(main, "open_file", calls.append)
    monkeypatch.setattr(
        main, "process_pdf", lambda source, output, seed: {"output_pdf": output}
    )
    monkeypatch.setattr("sys.argv", ["main.py", "report.pdf", *flags])
    assert main.main() == 0
    assert calls == [str(tmp_path / "report_synthetic.pdf")] * opened


def test_tilde_is_the_home_folder():
    assert main.to_path(r"~\a.pdf") == Path.home() / "a.pdf"
