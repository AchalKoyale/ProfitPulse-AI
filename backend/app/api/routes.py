"""FastAPI REST API routes for ProfitPulse AI."""

from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, Response

from app.analytics.rfm import compute_rfm_segmentation
from app.analytics.simulator import run_financial_simulation
from app.database.db import load_active_transactions, save_simulation_run
from app.models.schemas import SimulationRequest
from app.services.business_context import get_business_understanding
from app.services.dataset_generator import SAMPLE_CSV_PATH, SAMPLE_XLSX_PATH
from app.services.pipeline import (
    ingest_uploaded_file,
    initialize_simulated_dataset_if_needed,
    load_simulated_baseline,
    run_full_analytics_bundle,
)
from app.services.reporting import export_analytical_csv, generate_executive_pdf_report
from app.utils.calculations import sanitize_for_json


router = APIRouter(prefix="/api")


@router.get("/health")
def health_check():
    dataset = initialize_simulated_dataset_if_needed()
    return sanitize_for_json({
        "status": "ok",
        "active_dataset": {
            "dataset_id": dataset["dataset_id"],
            "name": dataset["name"],
            "source_type": dataset["source_type"],
            "is_simulated": dataset["is_simulated"],
            "uploaded_at": dataset["uploaded_at"],
            "raw_row_count": dataset["raw_row_count"],
            "clean_row_count": dataset["clean_row_count"],
            "capabilities": dataset["capabilities"],
        },
    })


@router.get("/business-understanding")
def business_understanding():
    return get_business_understanding()


@router.get("/analytics/overview")
def get_analytics_bundle(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
):
    bundle = run_full_analytics_bundle(
        start_date=start_date,
        end_date=end_date,
        region=region,
        category=category,
    )
    return sanitize_for_json(bundle)


@router.post("/data/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    try:
        dataset = ingest_uploaded_file(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse dataset: {exc}") from exc

    return sanitize_for_json({
        "message": "Dataset uploaded, cleaned, validated, and persisted successfully.",
        "dataset": {
            "dataset_id": dataset["dataset_id"],
            "name": dataset["name"],
            "source_type": dataset["source_type"],
            "is_simulated": dataset["is_simulated"],
            "raw_row_count": dataset["raw_row_count"],
            "clean_row_count": dataset["clean_row_count"],
            "capabilities": dataset["capabilities"],
        },
        "cleaning_summary": dataset["cleaning_summary"],
    })


@router.post("/data/reset-simulated")
def reset_to_simulated():
    dataset = load_simulated_baseline()
    return {
        "message": "Restored simulated NovaCart Commerce baseline dataset.",
        "dataset": {
            "dataset_id": dataset["dataset_id"],
            "name": dataset["name"],
            "is_simulated": dataset["is_simulated"],
            "raw_row_count": dataset["raw_row_count"],
            "clean_row_count": dataset["clean_row_count"],
        },
    }


@router.get("/data/sample-template/{fmt}")
def download_sample_template(fmt: str):
    initialize_simulated_dataset_if_needed()
    if fmt == "csv" and SAMPLE_CSV_PATH.exists():
        return FileResponse(
            path=str(SAMPLE_CSV_PATH),
            media_type="text/csv",
            filename="ecommerce_sample_template.csv",
        )
    if fmt == "xlsx" and SAMPLE_XLSX_PATH.exists():
        return FileResponse(
            path=str(SAMPLE_XLSX_PATH),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="ecommerce_sample_template.xlsx",
        )
    raise HTTPException(status_code=404, detail="Sample template format not found. Use 'csv' or 'xlsx'.")


@router.post("/simulator/run")
def run_simulator(req: SimulationRequest):
    dataset = initialize_simulated_dataset_if_needed()
    df = load_active_transactions(
        dataset_id=dataset["dataset_id"],
        start_date=req.start_date,
        end_date=req.end_date,
        region=req.region,
        category=req.category,
    )
    rfm = compute_rfm_segmentation(df, dataset["capabilities"])
    result = run_financial_simulation(df, dataset["capabilities"], rfm, req)
    if result.get("available"):
        save_simulation_run(
            dataset["dataset_id"],
            datetime.now(timezone.utc).isoformat(),
            req.model_dump(),
            result,
        )
    return sanitize_for_json(result)


@router.post("/reports/pdf")
def download_pdf_report(
    sim_request: Optional[SimulationRequest] = None,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
):
    bundle = run_full_analytics_bundle(
        start_date=start_date,
        end_date=end_date,
        region=region,
        category=category,
    )
    df = load_active_transactions(
        dataset_id=bundle["dataset"]["dataset_id"],
        start_date=start_date,
        end_date=end_date,
        region=region,
        category=category,
    )
    if df.empty:
        raise HTTPException(status_code=400, detail="Cannot generate PDF report for empty filtered dataset.")
    pdf_bytes = generate_executive_pdf_report(bundle, df, sim_request)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="profitpulse_executive_report.pdf"'},
    )


@router.get("/reports/csv/{export_type}")
def download_csv_export(
    export_type: str,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
):
    bundle = run_full_analytics_bundle(
        start_date=start_date,
        end_date=end_date,
        region=region,
        category=category,
    )
    df = load_active_transactions(
        dataset_id=bundle["dataset"]["dataset_id"],
        start_date=start_date,
        end_date=end_date,
        region=region,
        category=category,
    )
    try:
        filename, csv_bytes = export_analytical_csv(export_type, bundle, df)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
