from fastapi import APIRouter, Depends

from app.core.deps import require_customer

# Every endpoint added to this router is protected automatically.
# Later: router.include_router(some_module.router)
router = APIRouter(prefix="/api/customer", tags=["Customer"], dependencies=[Depends(require_customer)])


@router.get("/ping")  # TEMPORARY: used to test role checks, delete in Phase 4
def ping():
    return {"ok": True, "area": "customer"}