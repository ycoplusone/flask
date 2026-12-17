import re
from datetime import datetime, timedelta

from flask import Blueprint, render_template, request

from app.logics.marco_stats import getMarcoStats

marco_stats_bp = Blueprint('marco_stats_bp', __name__)

_YMD = re.compile(r'^\d{8}$')


def _ymd(value: str, default: str) -> str:
    """'YYYY-MM-DD' 또는 'YYYYMMDD' -> 'YYYYMMDD'. 형식이 틀리면 기본값"""
    v = (value or '').replace('-', '').strip()
    return v if _YMD.match(v) else default


def _view(ymd: str) -> str:
    """'YYYYMMDD' -> 'YYYY-MM-DD' (date input 표시용)"""
    return f'{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}'


@marco_stats_bp.route('/marco_stats', methods=['GET'])
def marco_stats():
    """캐치통계: 기간별 기프티콘 대상 수신 건수를 번호별로 집계 (기본: 최근 7일)"""
    now = datetime.now()
    start_dt = _ymd(request.args.get('start_dt'), (now - timedelta(days=6)).strftime('%Y%m%d'))
    end_dt = _ymd(request.args.get('end_dt'), now.strftime('%Y%m%d'))
    if start_dt > end_dt:
        start_dt, end_dt = end_dt, start_dt

    rows = getMarcoStats(start_dt, end_dt)

    total_cnt = sum(r['cnt'] for r in rows)
    return render_template(
        'textcatch/marco_stats.html',
        rows=rows,
        total_cnt=total_cnt,
        phone_count=len(rows),
        start_dt_view=_view(start_dt),
        end_dt_view=_view(end_dt),
    )
