"""End-to-end API tests covering health, filtering, CSV/Excel upload, simulator, PDF & CSV exports."""

import io
import sys
from pathlib import Path
import pandas as pd
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app


client = TestClient(app)


def test_health_and_filtered_analytics():
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["active_dataset"]["clean_row_count"] >= 5000

    res_filtered = client.get("/api/analytics/overview?region=East&category=Electronics")
    assert res_filtered.status_code == 200
    fb = res_filtered.json()
    assert fb["dataset"]["filtered_row_count"] < fb["dataset"]["clean_row_count"]
    assert len(fb["eda"]["regional_performance"]) == 1
    assert fb["eda"]["regional_performance"][0]["region"] == "East"


def test_simulator_pdf_and_csv_endpoints():
    sim_res = client.post(
        "/api/simulator/run",
        json={
            "price_change_pct": 3.0,
            "discount_rate_pct": 12.0,
            "marketing_spend_change_pct": -5.0,
            "retention_rate_delta_pts": 4.0,
            "operating_cost_change_pct": -2.0,
        },
    )
    assert sim_res.status_code == 200
    sim_data = sim_res.json()
    assert sim_data["is_scenario_estimate"] is True
    assert sim_data["scenario_estimate"]["net_profit"] > sim_data["actual_baseline"]["net_profit"]

    pdf_res = client.post("/api/reports/pdf")
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content[:4] == b"%PDF"

    csv_res = client.get("/api/reports/csv/recommendations")
    assert csv_res.status_code == 200
    assert "identified_problem" in csv_res.text


def test_csv_and_excel_upload_then_reset_simulated():
    df = pd.DataFrame(
        [
            {"order_date": "2025-01-10", "product_name": "Item 1", "category": "Cat1", "region": "North", "quantity": 2, "unit_price": 60.0, "discount_pct": 0.1},
            {"order_date": "2025-02-14", "product_name": "Item 2", "category": "Cat2", "region": "South", "quantity": 1, "unit_price": 80.0, "discount_pct": 0.0},
        ]
    )

    # Excel upload
    xlsx_buf = io.BytesIO()
    df.to_excel(xlsx_buf, index=False, engine="openpyxl")
    xlsx_buf.seek(0)
    up_xlsx = client.post(
        "/api/data/upload",
        files={"file": ("test_upload.xlsx", xlsx_buf.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert up_xlsx.status_code == 200
    assert up_xlsx.json()["dataset"]["is_simulated"] is False
    assert up_xlsx.json()["dataset"]["clean_row_count"] == 2
    assert up_xlsx.json()["dataset"]["capabilities"]["has_full_operating_costs"] is False

    # Verify graceful degradation on minimal uploaded dataset
    ov = client.get("/api/analytics/overview").json()
    assert ov["churn"]["available"] is False
    assert ov["forecast"]["available"] is False
    assert ov["inventory"]["available"] is False

    # CSV upload
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    up_csv = client.post(
        "/api/data/upload",
        files={"file": ("test_upload.csv", csv_bytes, "text/csv")},
    )
    assert up_csv.status_code == 200

    # Restore simulated dataset so app stays ready with >=5,000 rows
    reset = client.post("/api/data/reset-simulated")
    assert reset.status_code == 200
    assert reset.json()["dataset"]["is_simulated"] is True
    assert reset.json()["dataset"]["clean_row_count"] >= 5000
