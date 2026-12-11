import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_and_list_habit():
    r = client.post("/habits", json={"name": "Read 20 minutes"})
    assert r.status_code == 200
    hid = r.json()["id"]
    r2 = client.get("/habits")
    assert r2.status_code == 200
    assert any(h["id"] == hid for h in r2.json())


def test_checkin_flow():
    hid = client.post("/habits", json={"name": "Stretch"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 200
    r2 = client.get(f"/habits/{hid}/checkins")
    assert r2.json() == ["2026-09-22"]


def test_checkin_unknown_habit_404():
    r = client.post("/habits/99999/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 404


@pytest.mark.parametrize("bad_name", ["", "   ", "\t\n"])
def test_create_habit_rejects_empty_name(bad_name: str):
    r = client.post("/habits", json={"name": bad_name})
    assert r.status_code == 422
    assert "habit name must not be empty" in r.text


def test_create_habit_strips_whitespace():
    r = client.post("/habits", json={"name": "  Drink water  "})
    assert r.status_code == 200
    assert r.json()["name"] == "Drink water"


@pytest.mark.parametrize(
    "bad_day",
    [
        "",
        "not-a-date",
        "2026-9-22",
        "20260922",
        "09/22/2026",
        "2026-02-30",
        "2026-13-01",
    ],
)
def test_checkin_rejects_malformed_day(bad_day: str):
    hid = client.post("/habits", json={"name": "Walk"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": bad_day})
    assert r.status_code == 422
    assert "day must be a valid YYYY-MM-DD date" in r.text
