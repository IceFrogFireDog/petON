from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.exam_report import ExamReport
from app.schemas.exam_report import ExamReportCreateRequest, ExamReportResponse


router = APIRouter()


@router.post("/", response_model=ExamReportResponse)
def create_exam_report(data: ExamReportCreateRequest, db: Session = Depends(get_db)):
    report = ExamReport(
        pet_id=data.pet_id,
        hospital_id=data.hospital_id,
        exam_date=data.exam_date,
        title=data.title,
        summary=data.summary,
        file_path=data.file_path,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/pet/{pet_id}", response_model=list[ExamReportResponse])
def get_exam_reports(pet_id: int, db: Session = Depends(get_db)):
    return (
        db.query(ExamReport)
        .filter(ExamReport.pet_id == pet_id)
        .order_by(ExamReport.exam_date.desc())
        .all()
    )


@router.delete("/{report_id}")
def delete_exam_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(ExamReport).filter(ExamReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="검사 리포트를 찾을 수 없습니다.")
    db.delete(report)
    db.commit()
    return {"message": "삭제되었습니다."}
