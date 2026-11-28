
import json

from fastapi import APIRouter
from fastapi.responses import Response

from performance import get_performance, optimize_memory
from advanced_analytics import get_advanced_analytics

router = APIRouter(prefix="/api/advanced")


@router.get("/performance")
def performance():

    return get_performance()


@router.post("/optimize")
def optimize():

    return optimize_memory()


@router.get("/analytics")
def analytics():

    return get_advanced_analytics()


@router.get("/report")
def report():

    data = get_advanced_analytics()

    return Response(
        content=json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        media_type="application/json",
        headers={
            "Content-Disposition":
                "attachment; filename=omnivision_analytics.json"
        }
    )
