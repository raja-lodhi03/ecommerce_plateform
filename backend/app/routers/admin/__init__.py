from fastapi import APIRouter, Depends

from app.core.deps import require_admin
from app.routers.admin import categories, coupons, customers, sellers

# One line protects EVERY endpoint in the admin area
router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])

router.include_router(sellers.router)
router.include_router(customers.router)
router.include_router(categories.router)
router.include_router(coupons.router)