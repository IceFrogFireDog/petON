from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    admin,
    pets,
    medical_records,
    vaccinations,
    prescriptions,
    health_logs,
    notifications,
    ocr,
    recommendations,
    hospitals,
    disease_prediction,
    uploads,
    exam_reports,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(pets.router, prefix="/pets", tags=["pets"])
api_router.include_router(medical_records.router, prefix="/medical-records", tags=["medical-records"])
api_router.include_router(vaccinations.router, prefix="/vaccinations", tags=["vaccinations"])
api_router.include_router(prescriptions.router, prefix="/prescriptions", tags=["prescriptions"])
api_router.include_router(health_logs.router, prefix="/health-logs", tags=["health-logs"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(ocr.router, prefix="/ocr", tags=["ocr"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(hospitals.router, prefix="/hospitals", tags=["hospitals"])
api_router.include_router(disease_prediction.router, prefix="/disease-prediction", tags=["disease-prediction"])
api_router.include_router(uploads.router, prefix="/uploads", tags=["uploads"])
api_router.include_router(exam_reports.router, prefix="/exam-reports", tags=["exam-reports"])
