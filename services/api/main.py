"""Compose the local PADX API and register its domain and transaction routers."""
from services.api.journey_observability import install_journey_observability
from fastapi import FastAPI
from services.api.scheduling import router as scheduling_router
from services.api.data_products import router as data_product_router
from services.api.decisions import router as decisions_router
from services.api.provider_validation import router as provider_validation_router
from services.api.scheduling_duration import router as duration_router


app = FastAPI(title="PADX Local Reference API")
install_journey_observability(app)
app.include_router(scheduling_router)
app.include_router(data_product_router)
app.include_router(decisions_router)
app.include_router(provider_validation_router)
app.include_router(duration_router)


@app.get("/health")
def health():
    """Return API liveness without claiming database readiness."""
    return {"status": "ok", "service": "padx-reference-api"}
