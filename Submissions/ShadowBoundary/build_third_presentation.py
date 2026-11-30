"""Build the third-presentation deck from the course presentation template."""

from __future__ import annotations

import sys
import zipfile
from io import BytesIO
from datetime import date, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import audit

ASSET_DIR = Path(__file__).resolve().parent
SOURCE_DECK = ASSET_DIR / "Shadow_Boundary_Second_Presentation.pptx"
OUTPUT_DECK = ASSET_DIR / "Shadow_Boundary_Third_Presentation.pptx"
EMU_PER_INCH = 914400

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)


def tag(prefix: str, name: str) -> str:
    return f"{{{NS[prefix]}}}{name}"


def parse_xml(data: bytes) -> ET.Element:
    for _, (prefix, uri) in ET.iterparse(BytesIO(data), events=("start-ns",)):
        ET.register_namespace(prefix or "", uri)
    return ET.fromstring(data)


def restore_second_presentation_text() -> None:
    restores = {
        ASSET_DIR / "Shadow_Boundary_Game_Description_and_Progress.pptx": {
            "ppt/slides/slide3.xml": (
                (
                    "완료: 상자 · 스위치 · 출구 · 3개 구간",
                    "완료: 상자 · 스위치 · 출구 한 구간",
                ),
                ("남은 작업: 최종 플레이 테스트", "남은 작업: 계획한 세 구간 완성"),
            )
        },
        SOURCE_DECK: {
            "ppt/slides/slide3.xml": (
                (
                    "완료: 상자 · 스위치 · 출구 · 3개 구간",
                    "완료: 상자 · 스위치 · 출구 한 구간",
                ),
                ("남은 작업: 최종 플레이 테스트", "남은 작업: 계획한 세 구간 완성"),
            ),
            "ppt/slides/slide4.xml": (
                ("시연 데모는 계획한 3개 스테이지", "시연 데모는 검증용 1개 스테이지"),
                ("PPT·대본·3개 스테이지 데모 준비", "PPT·대본·실행 데모 파일 준비"),
            ),
        },
    }

    for path, replacements_by_member in restores.items():
        temporary = path.with_suffix(".restore.tmp.pptx")
        with zipfile.ZipFile(path, "r") as source, zipfile.ZipFile(
            temporary, "w", zipfile.ZIP_DEFLATED
        ) as output:
            for entry in source.infolist():
                data = source.read(entry.filename)
                replacements = replacements_by_member.get(entry.filename, ())
                if replacements:
                    text = data.decode("utf-8")
                    for old, new in replacements:
                        if old in text:
                            text = text.replace(old, new, 1)
                        elif new not in text:
                            raise ValueError(f"Expected presentation text not found: {old}")
                    data = text.encode("utf-8")
                output.writestr(entry, data)
        temporary.replace(path)


def replace_paragraph_text(root: ET.Element, old: str, new: str) -> None:
    for paragraph in root.findall(".//a:p", NS):
        runs = paragraph.findall(".//a:t", NS)
        previous = "".join(run.text or "" for run in runs)
        if old in previous:
            runs[0].text = previous.replace(old, new, 1)
            for run in runs[1:]:
                run.text = ""
            return
    raise ValueError(f"Presentation text not found: {old}")


def emu(inches: float) -> int:
    return round(inches * EMU_PER_INCH)


def add_shape(
    tree: ET.Element,
    shape_id: int,
    name: str,
    x: int,
    y: int,
    width: int,
    height: int,
    fill: str | None = None,
    text: str | None = None,
    font_size: int = 16,
    color: str = "F8FAFC",
    bold: bool = False,
) -> None:
    shape = ET.SubElement(tree, tag("p", "sp"))
    non_visual = ET.SubElement(shape, tag("p", "nvSpPr"))
    ET.SubElement(
        non_visual,
        tag("p", "cNvPr"),
        {"id": str(shape_id), "name": name},
    )
    ET.SubElement(non_visual, tag("p", "cNvSpPr"))
    ET.SubElement(non_visual, tag("p", "nvPr"))

    properties = ET.SubElement(shape, tag("p", "spPr"))
    transform = ET.SubElement(properties, tag("a", "xfrm"))
    ET.SubElement(transform, tag("a", "off"), {"x": str(x), "y": str(y)})
    ET.SubElement(
        transform,
        tag("a", "ext"),
        {"cx": str(width), "cy": str(height)},
    )
    geometry = ET.SubElement(
        properties, tag("a", "prstGeom"), {"prst": "rect"}
    )
    ET.SubElement(geometry, tag("a", "avLst"))
    if fill:
        solid_fill = ET.SubElement(properties, tag("a", "solidFill"))
        ET.SubElement(solid_fill, tag("a", "srgbClr"), {"val": fill})
    else:
        ET.SubElement(properties, tag("a", "noFill"))
    line = ET.SubElement(properties, tag("a", "ln"))
    ET.SubElement(line, tag("a", "noFill"))

    if text is None:
        return
    body = ET.SubElement(shape, tag("p", "txBody"))
    ET.SubElement(body, tag("a", "bodyPr"), {"wrap": "square", "anchor": "ctr"})
    ET.SubElement(body, tag("a", "lstStyle"))
    for line_text in text.split("\n"):
        paragraph = ET.SubElement(body, tag("a", "p"))
        ET.SubElement(paragraph, tag("a", "pPr"), {"algn": "l"})
        run = ET.SubElement(paragraph, tag("a", "r"))
        run_properties = ET.SubElement(
            run,
            tag("a", "rPr"),
            {
                "lang": "ko-KR",
                "sz": str(font_size * 100),
                "b": "1" if bold else "0",
            },
        )
        run_fill = ET.SubElement(run_properties, tag("a", "solidFill"))
        ET.SubElement(run_fill, tag("a", "srgbClr"), {"val": color})
        for font_tag in ("latin", "ea", "cs"):
            ET.SubElement(
                run_properties,
                tag("a", font_tag),
                {"typeface": "Malgun Gothic"},
            )
        text_node = ET.SubElement(run, tag("a", "t"))
        text_node.text = line_text
        ET.SubElement(paragraph, tag("a", "endParaRPr"), {"lang": "ko-KR"})


def reset_slide(xml_data: bytes, width: int, height: int) -> ET.Element:
    root = parse_xml(xml_data)
    tree = root.find(".//p:spTree", NS)
    if tree is None:
        raise ValueError("Missing slide shape tree")
    group_properties = list(tree)[:2]
    tree.clear()
    tree.extend(group_properties)
    add_shape(tree, 2, "Background", 0, 0, width, height, fill="0B1220")
    add_shape(
        tree,
        3,
        "Slide title",
        emu(0.65),
        emu(0.35),
        emu(12),
        emu(0.55),
        text="",
        font_size=26,
        bold=True,
    )
    return root


def add_slide_title(tree: ET.Element, title: str, subtitle: str) -> None:
    shapes = tree.findall("p:sp", NS)
    title_box, = [
        shape
        for shape in shapes
        if shape.find("p:nvSpPr/p:cNvPr", NS).attrib.get("name") == "Slide title"
    ]
    title_text = title_box.find(".//a:t", NS)
    title_text.text = title
    add_shape(
        tree,
        max(int(shape.find("p:nvSpPr/p:cNvPr", NS).attrib["id"]) for shape in tree.findall("p:sp", NS)) + 1,
        "Slide subtitle",
        emu(0.68),
        emu(0.95),
        emu(12),
        emu(0.35),
        text=subtitle,
        font_size=11,
        color="94A3B8",
    )


def add_text(
    tree: ET.Element,
    shape_id: int,
    name: str,
    x: float,
    y: float,
    width: float,
    height: float,
    text: str,
    size: int,
    color: str = "F8FAFC",
    bold: bool = False,
) -> None:
    add_shape(
        tree,
        shape_id,
        name,
        emu(x),
        emu(y),
        emu(width),
        emu(height),
        text=text,
        font_size=size,
        color=color,
        bold=bold,
    )


def make_intro_slide(xml_data: bytes, width: int, height: int) -> ET.Element:
    root = reset_slide(xml_data, width, height)
    tree = root.find(".//p:spTree", NS)
    add_slide_title(
        tree,
        "게임 소개",
        "SHADOW BOUNDARY  |  그림자와 현실을 오가는 퍼즐",
    )

    cards = (
        (0.7, 1.65, "장르", "2D 퍼즐 플랫폼 게임"),
        (6.8, 1.65, "목표", "상자를 밀어 스위치를 켜고\n상단 출구로 탈출"),
        (0.7, 4.0, "핵심 규칙", "Z 키로 세계 전환\n발판을 바꿔가며 위로 이동"),
        (6.8, 4.0, "조작법", "← → / A D 이동 · Space 점프\nZ 세계 전환 · E 상자 밀기 · R 재시작"),
    )
    shape_id = 5
    for x, y, heading, content in cards:
        add_shape(
            tree,
            shape_id,
            f"{heading} card",
            emu(x),
            emu(y),
            emu(5.8),
            emu(1.95),
            fill="17243A",
        )
        add_text(
            tree,
            shape_id + 1,
            f"{heading} heading",
            x + 0.25,
            y + 0.22,
            5.3,
            0.35,
            heading,
            16,
            "93C5FD",
            True,
        )
        add_text(
            tree,
            shape_id + 2,
            f"{heading} details",
            x + 0.25,
            y + 0.72,
            5.3,
            1.0,
            content,
            18,
        )
        shape_id += 3
    return root


def make_stats_slide(
    xml_data: bytes,
    width: int,
    height: int,
    history_ref: str,
    commits: list[tuple[date, str, str, datetime, datetime]],
) -> ET.Element:
    root = reset_slide(xml_data, width, height)
    tree = root.find(".//p:spTree", NS)
    first_day = min(item[0] for item in commits)
    report_day = date.today()
    duration = (report_day - first_day).days + 1
    daily = audit.Counter(item[0] for item in commits)
    active_days = len(daily)
    busiest_day, busiest_count = max(
        daily.items(), key=lambda item: (item[1], item[0])
    )
    anomalies = sum(
        authored_at.date() > report_day
        or committed_at.date() > report_day
        or abs((authored_at - committed_at).total_seconds()) >= 24 * 60 * 60
        for _, _, _, authored_at, committed_at in commits
    )
    add_slide_title(
        tree,
        "Git 개발 통계",
        f"집계 기준: {history_ref} · 기준일 {report_day.isoformat()} · 미커밋 변경 제외",
    )

    cards = (
        (0.45, "첫 커밋", first_day.isoformat()),
        (3.68, "보고서 기준일", report_day.isoformat()),
        (6.91, "관찰 기간", f"{duration}일"),
        (10.14, "전체 커밋", f"{len(commits)}회"),
    )
    for index, (x, label, value) in enumerate(cards):
        shape_id = 5 + index * 2
        add_shape(
            tree,
            shape_id,
            f"{label} card",
            emu(x),
            emu(1.4),
            emu(2.95),
            emu(1.0),
            fill="17243A",
        )
        add_text(
            tree,
            shape_id + 1,
            f"{label} statistic",
            x + 0.12,
            1.53,
            2.71,
            0.72,
            f"{label}\n{value}",
            15,
            "BFDBFE",
            True,
        )

    chart_title_y = 2.65
    add_text(tree, 15, "Daily chart heading", 0.75, chart_title_y, 6, 0.35, "일별 커밋 수", 16, bold=True)
    first_x, baseline, chart_width, max_height = 0.8, 5.2, 11.7, 2.05
    span = duration
    max_count = max(daily.values())
    slot_width = chart_width / span
    for offset in range(span):
        day = date.fromordinal(first_day.toordinal() + offset)
        count = daily[day]
        if not count:
            continue
        bar_height = max(0.035, max_height * count / max_count)
        add_shape(
            tree,
            20 + offset,
            f"Commits {day.isoformat()} ({count})",
            emu(first_x + slot_width * offset + slot_width * 0.18),
            emu(baseline - bar_height),
            emu(max(0.018, slot_width * 0.62)),
            emu(bar_height),
            fill="60A5FA",
        )
    add_shape(
        tree,
        1000,
        "Chart baseline",
        emu(first_x),
        emu(baseline),
        emu(chart_width),
        emu(0.015),
        fill="64748B",
    )
    add_text(tree, 1001, "Chart start date", first_x, 5.27, 2.2, 0.25, first_day.isoformat(), 9, "94A3B8")
    add_text(tree, 1002, "Chart end date", first_x + chart_width - 2.2, 5.27, 2.2, 0.25, report_day.isoformat(), 9, "94A3B8")
    add_shape(tree, 1003, "Activity summary card", emu(0.8), emu(5.7), emu(11.7), emu(0.76), fill="17243A")
    add_text(
        tree,
        1004,
        "Activity summary",
        1.0,
        5.77,
        11.3,
        0.62,
        (
            f"최다 활동일 {busiest_day.isoformat()} · {busiest_count}회"
            f"    활동일 {active_days}/{duration}일 ({active_days / duration * 100:.1f}%)\n"
            f"일평균 {len(commits) / duration:.2f}회 · 활동일 평균 {len(commits) / active_days:.2f}회"
            f" · 시각 이상 신호 {anomalies}건"
        ),
        11,
        "BFDBFE",
        True,
    )
    add_text(
        tree,
        1005,
        "Report filename",
        0.8,
        6.65,
        11.5,
        0.3,
        "상세 그래프와 커밋 목록: git-audit-report.html",
        10,
        "94A3B8",
    )
    return root


def make_demo_slide(xml_data: bytes, width: int, height: int) -> ET.Element:
    root = reset_slide(xml_data, width, height)
    tree = root.find(".//p:spTree", NS)
    add_slide_title(
        tree,
        "게임 시연 영상",
        "실제 플레이 녹화본을 삽입하고 영상·링크를 직접 재생해 확인",
    )
    add_shape(
        tree,
        5,
        "Video insertion area",
        emu(0.7),
        emu(1.55),
        emu(8.15),
        emu(4.6),
        fill="111827",
    )
    add_text(
        tree,
        6,
        "Video insertion notice",
        1.0,
        3.05,
        7.55,
        1.3,
        "실제 게임 플레이 영상 삽입 영역\n아직 녹화된 영상은 제공되지 않았습니다",
        20,
        "FCA5A5",
        True,
    )
    add_shape(
        tree,
        7,
        "Demo checklist card",
        emu(9.15),
        emu(1.55),
        emu(3.45),
        emu(4.6),
        fill="17243A",
    )
    add_text(
        tree,
        8,
        "Demo checklist",
        9.4,
        1.85,
        3.0,
        3.9,
        "시연 순서\n\n1. 이동과 점프\n2. Z 키로 세계 전환\n3. 상자를 밀어 스위치 작동\n4. 열린 출구로 이동\n\n실행: run_shadow_boundary_demo.bat",
        15,
        "F8FAFC",
    )
    add_text(
        tree,
        9,
        "Upload requirement",
        0.8,
        6.55,
        11.8,
        0.45,
        "1분 30초 영상에 게임 소개·Git 통계·실제 시연 포함 → YouTube 업로드 → 링크를 e-class 제출",
        11,
        "BFDBFE",
    )
    return root


def main() -> None:
    restore_second_presentation_text()
    root = audit.repository_root()
    history_ref = audit.resolve_history_ref(root)
    commits = audit.load_commits(root, history_ref)

    with zipfile.ZipFile(SOURCE_DECK, "r") as source:
        presentation = parse_xml(source.read("ppt/presentation.xml"))
        size = presentation.find(".//p:sldSz", NS)
        if size is None:
            raise ValueError("Slide dimensions not found in presentation.xml")
        width, height = int(size.attrib["cx"]), int(size.attrib["cy"])

        updates: dict[str, bytes] = {}
        slide1 = parse_xml(source.read("ppt/slides/slide1.xml"))
        replace_paragraph_text(slide1, "2차 프로젝트 발표", "3차 프로젝트 발표")
        replace_paragraph_text(
            slide1,
            "목차 | 게임 설명 · 개발 진행 · 기획 변경",
            "목차 | 게임 소개 · Git 개발 통계 · 게임 시연",
        )
        updates["ppt/slides/slide1.xml"] = ET.tostring(
            slide1, encoding="utf-8", xml_declaration=True
        )

        slides = (
            ("ppt/slides/slide2.xml", make_intro_slide),
            (
                "ppt/slides/slide3.xml",
                lambda path, w, h: make_stats_slide(path, w, h, history_ref, commits),
            ),
            ("ppt/slides/slide4.xml", make_demo_slide),
        )
        for member, factory in slides:
            root = factory(source.read(member), width, height)
            updates[member] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

        temporary = OUTPUT_DECK.with_suffix(".tmp.pptx")
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as output:
            for entry in source.infolist():
                output.writestr(entry, updates.get(entry.filename, source.read(entry.filename)))
    temporary.replace(OUTPUT_DECK)

    with zipfile.ZipFile(OUTPUT_DECK) as result:
        invalid_member = result.testzip()
        if invalid_member:
            raise zipfile.BadZipFile(f"Corrupt presentation member: {invalid_member}")
    print(f"Presentation created: {OUTPUT_DECK}")
    print(f"Statistics source: {history_ref} ({len(commits)} commits)")


if __name__ == "__main__":
    main()
