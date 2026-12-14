"""FastAPI application entrypoint for ProfitPulse AI."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.services.pipeline import initialize_simulated_dataset_if_needed


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_simulated_dataset_if_needed()
    yield


app = FastAPI(
    title="ProfitPulse AI — Business Performance Analytics & Strategic Decision Intelligence",
    description="End-to-end e-commerce business consulting, data quality, EDA, ML churn, forecasting, RCA, and financial simulation API.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "name": "ProfitPulse AI API",
        "docs": "/docs",
        "health": "/api/health",
    }
