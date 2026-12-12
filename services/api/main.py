from fastapi import FastAPI
from services.api.scheduling import router as scheduling_router

app = FastAPI(title="PADX Local Reference API")
app.include_router(scheduling_router)

@app.get("/health")
def health():
    return {"status": "ok", "service": "padx-reference-api"}
