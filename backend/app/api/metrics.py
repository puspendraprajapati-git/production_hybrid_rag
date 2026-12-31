from fastapi import APIRouter

router = APIRouter(
    prefix="/api/metrics",
    tags=["Metrics"]
)

request_metrics = []


@router.get("/")
def get_metrics():

    if not request_metrics:
        return {
            "total_requests": 0,
            "average_latency_ms": 0
        }

    total = len(request_metrics)

    average = sum(
        item["total_latency_ms"]
        for item in request_metrics
    ) / total

    return {
        "total_requests": total,
        "average_latency_ms": round(average, 2),
        "requests": request_metrics
    }