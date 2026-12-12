# Phase 2 - Governed Provider and Practice Information Data Product

## Add files

Extract the ZIP into your local PADX repository root. It adds `services/api/data_products.py`, `services/api/tests/test_data_products.py` and `contracts/provider-practice/README.md`. It does not overwrite Scheduling code or your existing `main.py`.

## Register the router in existing `services/api/main.py`

Add this import next to the existing imports:

    from services.api.data_products import router as data_product_router

Add this line after `app = FastAPI(...)` and before or after your existing Scheduling router registration:

    app.include_router(data_product_router)

Do not remove the existing Scheduling router or health endpoint.

## Verify in VS Code Dev Container

1. Run `python -m pytest services/api/tests -q`.
2. Restart Uvicorn with `python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000 --reload`.
3. Open `http://localhost:8000/docs` and look for Provider and Practice Data Product.
4. In Swagger, use the required header `X-Reference-Consumer` with value `padx-local-reference`.
5. Try the metadata and provider endpoints. Confirm that no write endpoint is exposed.
6. Commit with `git add services/api/data_products.py services/api/tests/test_data_products.py contracts/provider-practice services/api/main.py PHASE2_SETUP.md` then `git commit -m "Add governed provider and practice information product"`.

This package is read-only, uses synthetic data and requires no new database migration.
