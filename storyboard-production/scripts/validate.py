#!/usr/bin/env python3
"""Validate Markdown storyboard structure. Python 3.9+, no dependencies."""

import argparse
import re
import sys
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path


HEADER = (
    "镜号 场次 镜头组名称 景别 运镜 拍摄角度 机位 过肩过腰说明 "
    "镜头内容简述 台词旁白 音效 时长"
).split()
REQUIRED = (0, 1, 2, 3, 4, 5, 6, 8, 11)
SIZES = {"远景", "全景", "中全", "中景", "中近", "近景", "特写", "大特写"}
SCENE_ID = r"第([1-9][0-9]*)集第[1-9][0-9]*场"
SECONDS = r"([0-9]+(?:\.[0-9]+)?)"
SCENE_TOTAL = rf"本场镜头数 ([0-9]+) / 本场时长 {SECONDS}秒"
EPISODE_TOTAL = rf"总镜头数 ([0-9]+) / 总时长 {SECONDS}秒(?:[（(].+[）)])?"
TIME_RANGE = rf"{SECONDS}-{SECONDS}秒"
ALERT = rf"节奏提醒｜({SCENE_ID})·([0-9]+)｜[^｜]+｜[^｜]+"
FORBIDDEN_SOUND = re.compile(r"B[\s._-]*G[\s._-]*M|背景音乐|配乐", re.IGNORECASE)


@dataclass
class Scene:
    title: str
    episode: str
    line: int
    header: bool = False
    separator: bool = False
    subtotal: bool = False
    shots: int = 0
    end: Decimal = Decimal(0)
    long_shots: list = field(default_factory=list)


def split_cells(line):
    """Split on pipes preceded by an even number of escape characters."""
    cells = []
    start = 1
    escapes = 0
    for index, char in enumerate(line[1:], 1):
        if char == "|" and escapes % 2 == 0:
            cells.append(line[start:index].strip())
            start = index + 1
        escapes = escapes + 1 if char == "\\" else 0
    if start != len(line):
        cells.append(line[start:].strip())
    return cells


def validate_shot(scene, cells, line, errors):
    scene.shots += 1
    number = f"{scene.shots:02d}"
    if len(cells) != len(HEADER):
        errors.append(f"第{line}行：镜头必须有12列，实际 {len(cells)} 列")
        return
    missing = [HEADER[i] for i in REQUIRED if not cells[i]]
    if missing:
        errors.append(f"第{line}行：必填字段为空：{'、'.join(missing)}")
    if cells[0] != number or cells[1] != scene.title:
        errors.append(f"第{line}行：镜号与场次应为 {number} / {scene.title}")
    if re.split(r"[+＋]", cells[3], maxsplit=1)[0].strip() not in SIZES:
        errors.append(f"第{line}行：景别不在词库内")
    motion = [part.strip() for part in cells[4].split("→")]
    if len(motion) < 3 or not all(motion) or not re.fullmatch(
        r".+?(?:（[^（）]+）|\([^()]+\))", motion[-1]
    ):
        errors.append(f"第{line}行：运镜需写出起幅→路径→落幅（目的）")
    position = [part.strip() for part in cells[6].split("→")]
    if len(position) != 5 or not all(position):
        errors.append(f"第{line}行：机位须填写完整五段")
    elif position[3] != "不过肩过腰" and not cells[7]:
        errors.append(f"第{line}行：过肩过腰镜头缺独立说明")
    if FORBIDDEN_SOUND.search(cells[10]):
        errors.append(f"第{line}行：音效列禁止填写背景音乐")
    match = re.fullmatch(TIME_RANGE, cells[11])
    if not match:
        errors.append(f"第{line}行：时长须写为“起点-终点秒”")
        return
    start, stop = map(Decimal, match.groups())
    if start != scene.end or stop <= start:
        errors.append(f"第{line}行：时轴须从 {scene.end} 秒衔接，且终点大于起点")
    scene.end = stop
    if stop - start > 4:
        scene.long_shots.append(number)


def check_project(scenes, totals, alerts, expected, errors):
    titles = [scene.title for scene in scenes]
    if len(set(titles)) != len(titles):
        errors.append("同一项目内出现重复场次")
    if expected is not None and titles != expected:
        errors.append(f"场次覆盖或顺序有误，应为 {'、'.join(expected)}，实际 {'、'.join(titles)}")
    episodes = {}
    for scene in scenes:
        if not scene.header or not scene.separator or not scene.shots or not scene.subtotal:
            errors.append(f"第{scene.line}行：{scene.title} 缺完整分镜表或本场统计")
        for shot in scene.long_shots:
            if (scene.title, shot) not in alerts:
                errors.append(f"{scene.title}·{shot} 超4秒，缺节奏提醒")
        count, duration, _ = episodes.get(scene.episode, (0, Decimal(0), 0))
        episodes[scene.episode] = (count + scene.shots, duration + scene.end, scene.line)
    for episode, (count, duration, last_scene) in episodes.items():
        episode_total = totals.get(episode)
        if episode_total is None or episode_total[2] < last_scene:
            errors.append(f"第{episode}集缺集末统计")
        elif episode_total[:2] != (count, duration):
            errors.append(f"第{episode}集应统计为 {count} 镜 / {duration} 秒")


def validate(markdown, expected_projects):
    errors = []
    projects = []
    scenes, totals, alerts = [], {}, set()
    scene = None
    in_fence = False
    for line_number, raw in enumerate(markdown.splitlines(), 1):
        line = raw.strip()
        if line.startswith("```"):
            in_fence = not in_fence
        if in_fence:
            continue
        if line.startswith("# "):
            if scenes:
                projects.append((scenes, totals, alerts))
            scenes, totals, alerts = [], {}, set()
            scene = None
        heading = re.fullmatch(r"#{2,6} (" + SCENE_ID + ")", line)
        if heading:
            scene = Scene(heading[1], heading[2], line_number)
            scenes.append(scene)
            continue
        alert = re.fullmatch(ALERT, line)
        if alert:
            alerts.add((alert[1], alert[3]))
        if line.startswith("|"):
            if scene is None:
                errors.append(f"第{line_number}行：分镜表前须有“第X集第Y场”标题")
                continue
            cells = split_cells(line)
            if cells == HEADER:
                if scene.header:
                    errors.append(f"第{line_number}行：一场只能有一张表")
                scene.header = True
            elif all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
                if not scene.header or scene.separator or len(cells) != len(HEADER):
                    errors.append(f"第{line_number}行：表格分隔行有误")
                scene.separator = True
            elif not scene.header or not scene.separator or scene.subtotal:
                errors.append(f"第{line_number}行：镜头须位于固定表头之后、本场统计之前")
            else:
                validate_shot(scene, cells, line_number, errors)
        if scene is None:
            continue
        if line.startswith("本场镜头数"):
            subtotal = re.fullmatch(SCENE_TOTAL, line)
            if scene.subtotal or not subtotal or (
                int(subtotal[1]), Decimal(subtotal[2])
            ) != (scene.shots, scene.end):
                errors.append(f"第{line_number}行：本场统计应为 {scene.shots} 镜 / {scene.end} 秒")
            scene.subtotal = True
        if line.startswith("总镜头数"):
            total = re.fullmatch(EPISODE_TOTAL, line)
            if not total or scene.episode in totals or not scene.subtotal:
                errors.append(f"第{line_number}行：集末统计格式或位置有误")
            else:
                totals[scene.episode] = (int(total[1]), Decimal(total[2]), line_number)
    if scenes:
        projects.append((scenes, totals, alerts))
    if not projects:
        errors.append("找不到任何分镜场次")
    if expected_projects and len(expected_projects) != len(projects):
        errors.append(f"应检查 {len(expected_projects)} 篇分镜，实际找到 {len(projects)} 篇")
    for index, project in enumerate(projects):
        expected = expected_projects[index] if index < len(expected_projects) else None
        check_project(*project, expected, errors)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Markdown 分镜文件")
    parser.add_argument("--scenes", action="append", default=[], help="按项目提供逗号分隔的原稿场次")
    args = parser.parse_args()
    expected = [[scene.strip() for scene in value.split(",")] for value in args.scenes]
    if any(not re.fullmatch(SCENE_ID, scene) for project in expected for scene in project):
        parser.error("--scenes 必须使用“第X集第Y场”，多场用英文逗号隔开")
    try:
        markdown = args.file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    errors = validate(markdown, expected)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("分镜结构校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
