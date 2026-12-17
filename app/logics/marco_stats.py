"""
캐치통계 (/marco_stats) 로직

- 기간(base_dt) 안의 기프티콘 대상(gift_yn='Y') 수신 메시지를 수신번호(끝 8자리)별로 집계
- 고객번호(custom_no)는 번호관리(received_phone_list)와 끝 8자리로 매칭 (없으면 NULL)
"""
from sqlalchemy import text

from app import db


def getMarcoStats(start_dt: str, end_dt: str):
    """
    start_dt / end_dt : 조회 기준일(base_dt, YYYYMMDD) 범위
    반환: [{group_id, main_yn, custom_no, phone_number, cnt, day_cnt, d_avg_cnt}, ...] (그룹, 본회선 먼저, 고객번호, 전화번호 순)
    """
    sql = """
        SELECT b.group_id, b.main_yn, b.custom_no , substr(a.receiver,-8) phone_number 
             , COUNT(1)                                             AS cnt
             , COUNT(DISTINCT a.base_dt)                            AS day_cnt
             , ROUND(COUNT(1) / COUNT(DISTINCT a.base_dt), 0)       AS d_avg_cnt
        FROM received_messages a
        LEFT OUTER JOIN received_phone_list b
          ON (SUBSTR(a.receiver, -8) = SUBSTR(b.receiver, -8))
        WHERE a.gift_yn = 'Y'
          AND a.base_dt BETWEEN :start_dt AND :end_dt
        group by b.group_id , b.main_yn , b.custom_no , substr(a.receiver,-8)
        order by 1,2 desc,3,4
    """
    result = db.session.execute(text(sql), {'start_dt': start_dt, 'end_dt': end_dt})
    rows = [dict(r) for r in result.mappings()]
    for r in rows:
        r['d_avg_cnt'] = int(r['d_avg_cnt'] or 0)   # Decimal -> int
    return rows
