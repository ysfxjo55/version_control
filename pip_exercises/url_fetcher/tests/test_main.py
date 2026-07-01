import httpx

from main import fetch


def test_fetch_live(capsys):
    fetch("https://httpbin.org/get")
    captured = capsys.readouterr()
    assert "Status: 200" in captured.out
