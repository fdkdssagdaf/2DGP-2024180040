#!/usr/bin/env python3
"""Generate and open an HTML dashboard for the repository's Git activity."""

from __future__ import annotations

import html
import math
import subprocess
import webbrowser
from collections import Counter
from datetime import date, datetime
from pathlib import Path


LOG_FORMAT = "%H%x09%aI%x09%cI%x09%s"


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def repository_root() -> Path:
    try:
        root = git(Path.cwd(), "rev-parse", "--show-toplevel")
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            "Git 저장소를 찾지 못했습니다. 저장소 루트 폴더에서 "
            "`python audit.py`를 실행하세요."
        ) from error
    return Path(root)


def resolve_history_ref(root: Path) -> str:
    current_branch = git(root, "branch", "--show-current")
    candidates = ("HEAD", "origin/main", "refs/remotes/origin/main")
    for candidate in candidates:
        try:
            git(root, "rev-parse", "--verify", f"{candidate}^{{commit}}")
        except subprocess.CalledProcessError:
            continue
        if candidate == "HEAD" and current_branch:
            return current_branch
        return candidate
    raise RuntimeError(
        "집계할 Git 커밋 이력이 없습니다. 저장소를 확인하고 커밋이 있는지 살펴보세요."
    )


def repository_name(root: Path) -> str:
    try:
        remote = git(root, "remote", "get-url", "origin")
    except subprocess.CalledProcessError:
        return root.name
    return remote.rstrip("/").rsplit("/", 1)[-1].removesuffix(".git") or root.name


def load_commits(
    root: Path, history_ref: str
) -> list[tuple[date, str, str, datetime, datetime]]:
    output = git(root, "log", f"--format={LOG_FORMAT}", history_ref)
    commits = []
    for line in output.splitlines():
        commit_hash, authored, committed, subject = line.split("\t", 3)
        authored_at = datetime.fromisoformat(authored)
        committed_at = datetime.fromisoformat(committed)
        commits.append(
            (authored_at.date(), commit_hash, subject, authored_at, committed_at)
        )
    if not commits:
        raise RuntimeError(f"{history_ref}에 집계할 커밋이 없습니다.")
    return commits


def format_date(day: date) -> str:
    return f"{day.year}. {day.month}. {day.day}."


def make_chart(daily: Counter[date], first_day: date, report_day: date) -> str:
    days = (report_day - first_day).days + 1
    values = [
        (date.fromordinal(first_day.toordinal() + offset), daily[date.fromordinal(first_day.toordinal() + offset)])
        for offset in range(days)
    ]
    peak = max((count for _, count in values), default=0)
    y_max = max(4, math.ceil(peak / 4) * 4)

    width, height = 900, 390
    left, right, top, bottom = 54, 18, 20, 54
    plot_width, plot_height = width - left - right, height - top - bottom
    elements = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="0일을 포함한 일별 커밋 그래프">',
    ]
    for tick in range(5):
        value = y_max * tick / 4
        y = top + plot_height * (1 - tick / 4)
        elements.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" class="gridline"/>'
        )
        elements.append(
            f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" class="axis-label">{value:g}</text>'
        )

    slot = plot_width / max(1, days)
    bar_width = max(1.2, slot * 0.42)
    for index, (day, count) in enumerate(values):
        bar_height = plot_height * count / y_max
        x = left + index * slot + (slot - bar_width) / 2
        y = top + plot_height - bar_height
        title = html.escape(f"{format_date(day)} · {count}회")
        elements.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_width:.2f}" '
            f'height="{bar_height:.2f}" rx="1.5" class="bar"><title>{title}</title></rect>'
        )

    middle_day = values[len(values) // 2][0]
    for day, anchor, x in (
        (first_day, "start", left),
        (middle_day, "middle", left + plot_width / 2),
        (report_day, "end", width - right),
    ):
        elements.append(
            f'<text x="{x:.1f}" y="{height-14}" text-anchor="{anchor}" class="axis-label">'
            f'{day.month:02}-{day.day:02}</text>'
        )
    elements.append("</svg>")
    return "\n".join(elements)


def render_report(
    repo_name: str,
    branch_label: str,
    commits: list[tuple[date, str, str, datetime, datetime]],
    report_day: date,
) -> str:
    first_day = min(item[0] for item in commits)
    period_days = max(1, (report_day - first_day).days + 1)
    daily = Counter(
        item[0] for item in commits if first_day <= item[0] <= report_day
    )
    active_days = len(daily)
    active_rate = active_days / period_days * 100
    average_per_day = len(commits) / period_days
    average_per_active_day = len(commits) / active_days if active_days else 0
    busiest_day, busiest_count = (
        max(daily.items(), key=lambda item: (item[1], item[0]))
        if daily
        else (None, 0)
    )
    anomalies = sum(
        authored_at.date() > report_day
        or committed_at.date() > report_day
        or abs((authored_at - committed_at).total_seconds()) >= 24 * 60 * 60
        for _, _, _, authored_at, committed_at in commits
    )
    chart = make_chart(daily, first_day, report_day)
    safe_repo = html.escape(repo_name)
    safe_branch = html.escape(branch_label)
    busiest_label = (
        f"{format_date(busiest_day)} · {busiest_count}회"
        if busiest_day
        else "기록 없음"
    )
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_repo} | Git 개발 활동 보고서</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f2f4f8;color:#182033;font-family:"Malgun Gothic",Arial,sans-serif}}
main{{max-width:1320px;margin:0 auto;padding:34px 32px 42px}}
.eyebrow{{margin:0 0 7px;color:#3568d4;font-size:12px;font-weight:800;letter-spacing:.13em}}
h1{{margin:0;font-size:clamp(28px,4vw,40px);letter-spacing:-.04em}}
.subtitle{{margin:8px 0 22px;color:#718096;font-size:14px}}
.cards{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}}
.card,.panel{{background:#fff;border:1px solid #e6eaf0;border-radius:17px;box-shadow:0 7px 22px #26334d0b}}
.card{{min-height:91px;padding:17px 19px}}
.label{{color:#748095;font-size:12px;font-weight:700}}
.value{{margin-top:7px;font-size:clamp(19px,2.4vw,27px);font-weight:800;letter-spacing:-.035em}}
.unit{{font-size:13px;font-weight:600;color:#526078}}
.body-grid{{display:grid;grid-template-columns:minmax(0,2fr) minmax(270px,.95fr);gap:14px;margin-top:14px}}
.panel{{padding:19px}}
h2{{margin:0 0 12px;font-size:18px}}
.chart-caption{{float:right;color:#8b95a7;font-size:11px}}
svg{{display:block;width:100%;height:auto;overflow:visible}}
.gridline{{stroke:#e8edf3;stroke-width:1}}
.axis-label{{fill:#758197;font-size:11px}}
.bar{{fill:#3674e8}}
.summary-list{{display:grid;gap:10px}}
.summary-item{{padding:13px 14px;border:1px solid #e8edf3;border-radius:12px;background:#fbfcfe}}
.summary-item .label{{font-size:11px}}
.summary-item .value{{font-size:18px;margin-top:5px}}
.summary-item .detail{{margin-top:5px;color:#7a8495;font-size:11px;line-height:1.55}}
.signal{{color:{'#16845b' if anomalies == 0 else '#b45309'}}}
.footer{{margin-top:15px;color:#7b8494;font-size:11px;line-height:1.65}}
.print{{float:right;padding:8px 12px;border:0;border-radius:8px;background:#edf3ff;color:#2856aa;font:inherit;cursor:pointer}}
@media(max-width:850px){{.body-grid{{grid-template-columns:1fr}}}}
@media(max-width:620px){{main{{padding:22px 14px}}.cards{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media print{{body{{background:#fff}}main{{max-width:none;padding:0}}.print{{display:none}}.card,.panel{{box-shadow:none}}}}
</style>
</head>
<body><main>
<button class="print" onclick="window.print()">PDF / 인쇄</button>
<p class="eyebrow">GIT REPOSITORY AUDIT</p>
<h1>Git 개발 활동 보고서</h1>
<p class="subtitle">{safe_repo} · {safe_branch} · 집계 기준: 커밋 작성일</p>
<div class="cards">
  <div class="card"><div class="label">첫 커밋</div><div class="value">{format_date(first_day)}</div></div>
  <div class="card"><div class="label">보고서 기준일</div><div class="value">{format_date(report_day)}</div></div>
  <div class="card"><div class="label">관찰 기간</div><div class="value">{period_days}<span class="unit"> 일</span></div></div>
  <div class="card"><div class="label">전체 커밋</div><div class="value">{len(commits)}<span class="unit"> 회</span></div></div>
</div>
<div class="body-grid">
  <section class="panel">
    <span class="chart-caption">0일 날짜 포함</span>
    <h2>일별 커밋 추이</h2>
    {chart}
  </section>
  <section class="panel">
    <h2>활동 요약</h2>
    <div class="summary-list">
      <div class="summary-item"><div class="label">가장 활발한 날</div><div class="value">{busiest_label}</div></div>
      <div class="summary-item"><div class="label">활동일</div><div class="value">{active_days}일 ({active_rate:.1f}%)</div><div class="detail">전체 관찰 기간 대비</div></div>
      <div class="summary-item"><div class="label">하루 / 활동일 평균</div><div class="value">{average_per_day:.2f} / {average_per_active_day:.2f}회</div><div class="detail">전체 커밋을 관찰 일수 / 활동일로 나눈 값</div></div>
      <div class="summary-item"><div class="label">시각 이상 신호</div><div class="value signal">{anomalies}건</div><div class="detail">미래 작성 또는 작성·커밋 시각 24시간 이상 차이. 이상 신호가 조작을 의미하지는 않습니다.</div></div>
    </div>
  </section>
</div>
<p class="footer">집계 대상: {safe_branch}에서 도달 가능한 커밋. 미커밋 파일 변경은 통계에서 제외됩니다.<br>
상세 HTML 보고서 · audit.py로 생성 · 보고서 기준일: {report_day.isoformat()}</p>
</main></body></html>"""


def main() -> None:
    root = repository_root()
    history_ref = resolve_history_ref(root)
    commits = load_commits(root, history_ref)
    report_day = date.today()
    branch_label = (
        f"{history_ref} branch"
        if history_ref != "HEAD"
        else f"{git(root, 'branch', '--show-current')} branch"
    )
    report_path = root / "git-audit-report.html"
    report_path.write_text(
        render_report(repository_name(root), branch_label, commits, report_day),
        encoding="utf-8",
    )
    opened = webbrowser.open(report_path.resolve().as_uri(), new=2)
    print(f"보고서: {report_path.resolve()}")
    print(f"기준 브랜치: {branch_label}")
    print(f"첫 커밋: {min(item[0] for item in commits)}")
    print(f"관찰 기간: {(report_day - min(item[0] for item in commits)).days + 1}일")
    print(f"전체 커밋: {len(commits)}회")
    if not opened:
        print("브라우저 자동 열기에 실패했습니다. 위 보고서 경로를 브라우저에서 열어주세요.")


if __name__ == "__main__":
    main()
