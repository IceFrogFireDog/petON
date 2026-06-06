from datetime import date, timedelta


def calculate_next_vaccination_date(vaccination_date: date, months: int = 6):
    # 간단 버전: 30일 * 개월 수
    return vaccination_date + timedelta(days=30 * months)