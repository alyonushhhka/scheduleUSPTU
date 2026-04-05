import sys
import json
import re
import html
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Tuple, Optional
import urllib.parse
import requests
from requests import Session
from bs4 import BeautifulSoup
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QListWidget, QListWidgetItem,
    QLabel, QTabWidget, QHBoxLayout, QLineEdit,
    QComboBox, QSpinBox, QMessageBox,
    QDialog, QFormLayout, QStackedWidget,
    QScrollArea, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QSizePolicy,
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from datetime import date, timedelta

SOURCES_FILE = "sources.json"
BASE_URL = "https://raspisanie.rusoil.net/rasp_old/"

SESSION = Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
})

APP_STYLESHEET = """
    QWidget {
        background-color: #12161c;
        color: #e8eaed;
        font-size: 13px;
    }
    QMainWindow, QDialog {
        background-color: #12161c;
    }
    QTabWidget::pane {
        border: none;
        border-radius: 12px;
        background-color: #161b22;
        top: 0;
    }
    QTabBar::tab {
        background-color: transparent;
        color: #8b95a8;
        padding: 11px 20px;
        margin-right: 2px;
        border: none;
        border-bottom: 2px solid transparent;
        font-weight: 500;
    }
    QTabBar::tab:selected {
        background-color: transparent;
        color: #e8eaed;
        border-bottom: 2px solid #5eb0ff;
    }
    QTabBar::tab:hover:!selected {
        color: #c4cad4;
    }
    QGroupBox {
        font-weight: 500;
        color: #8b95a8;
        border: 1px solid #2a313c;
        border-radius: 12px;
        margin-top: 14px;
        padding: 20px 16px 16px 16px;
        background-color: #161b22;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 16px;
        padding: 0 6px;
        background-color: #161b22;
    }
    QPushButton {
        background-color: #2f6f9e;
        color: #f8fafc;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
    }
    QPushButton:hover {
        background-color: #3a7eb5;
    }
    QPushButton:pressed {
        background-color: #285f87;
    }
    QPushButton:disabled {
        background-color: #343b48;
        color: #6d7585;
    }
    QPushButton#btnDanger {
        background-color: #4a3040;
        color: #f0e6ea;
    }
    QPushButton#btnDanger:hover {
        background-color: #5c3a4d;
    }
    QPushButton#btnPrimary {
        background-color: #2f6f9e;
        font-size: 14px;
        padding: 12px 24px;
    }
    QLineEdit, QSpinBox {
        background-color: #1b2129;
        color: #e8eaed;
        border: 1px solid #343b48;
        border-radius: 8px;
        padding: 8px 11px;
        min-height: 22px;
        selection-background-color: #3d5a80;
    }
    QLineEdit:focus, QSpinBox:focus {
        border: 1px solid #4a9eff;
    }
    QComboBox {
        background-color: #1b2129;
        color: #e8eaed;
        border: 1px solid #343b48;
        border-radius: 8px;
        padding: 8px 11px;
        min-height: 22px;
        selection-background-color: #3d5a80;
    }
    QComboBox:focus {
        border: 1px solid #4a9eff;
    }
    QComboBox::drop-down {
        border: none;
        width: 28px;
    }
    QComboBox::down-arrow {
        width: 0;
        height: 0;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid #9aa3b5;
        margin-right: 8px;
    }
    QComboBox QAbstractItemView {
        background-color: #1b2129;
        color: #e8eaed;
        border: 1px solid #343b48;
        selection-background-color: #2d4a6e;
        selection-color: #ffffff;
        outline: none;
    }
    QListWidget {
        background-color: #1b2129;
        color: #e8eaed;
        border: 1px solid #2a313c;
        border-radius: 10px;
        padding: 8px;
        outline: none;
    }
    QListWidget::item {
        padding: 6px;
        border-radius: 4px;
    }
    QListWidget::item:selected {
        background-color: #2d4a6e;
        color: #ffffff;
    }
    QListWidget::item:hover:!selected {
        background-color: #2a3140;
    }
    QTableWidget {
        background-color: #1b2129;
        color: #e8eaed;
        gridline-color: #2a313c;
        border: 1px solid #2a313c;
        border-radius: 10px;
        alternate-background-color: #161b22;
    }
    QTableWidget::item:selected {
        background-color: #2d4a6e;
        color: #ffffff;
    }
    QHeaderView::section {
        background-color: #1e252e;
        color: #9aa5b5;
        padding: 11px 10px;
        border: none;
        border-bottom: 1px solid #2a313c;
        font-weight: 600;
    }
    QScrollArea {
        border: none;
        background-color: transparent;
    }
    QScrollBar:vertical {
        background-color: #1a1f28;
        width: 12px;
        border-radius: 6px;
        margin: 0;
    }
    QScrollBar::handle:vertical {
        background-color: #3d4555;
        border-radius: 6px;
        min-height: 32px;
    }
    QScrollBar::handle:vertical:hover {
        background-color: #4a5568;
    }
    QScrollBar:horizontal {
        background-color: #1a1f28;
        height: 12px;
        border-radius: 6px;
    }
    QScrollBar::handle:horizontal {
        background-color: #3d4555;
        border-radius: 6px;
        min-width: 32px;
    }
    QLabel {
        background-color: transparent;
        color: #e8eaed;
    }
    QCheckBox {
        color: #e8eaed;
        spacing: 8px;
    }
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 1px solid #4a5568;
        background-color: #1b2129;
    }
    QCheckBox::indicator:checked {
        background-color: #5eb0ff;
        border-color: #5eb0ff;
    }
    QMessageBox {
        background-color: #1a1f28;
    }
    QMessageBox QLabel {
        color: #e8eaed;
    }
"""

FILIAL_OPTIONS = [
    ("Уфа", 1),
    ("Октябрьский", 2),
    ("Салават", 3),
    ("Стерлитамак", 4),
]


def _combo_fit_contents(cb: QComboBox) -> None:
    cb.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)

WEEKDAY_ORDER = {
    "Пн": 1,
    "Пн.": 1,
    "Понедельник": 1,
    "Вт": 2,
    "Вт.": 2,
    "Вторник": 2,
    "Ср": 3,
    "Ср.": 3,
    "Среда": 3,
    "Чт": 4,
    "Чт.": 4,
    "Четверг": 4,
    "Пт": 5,
    "Пт.": 5,
    "Пятница": 5,
    "Сб": 6,
    "Сб.": 6,
    "Суббота": 6,
    "Вс": 7,
    "Вс.": 7,
    "Воскресенье": 7,
}


@dataclass
class Lesson:
    date: str
    pair: str
    discipline: str
    type: str
    owner: str
    priority: int
    groups: List[str] = field(default_factory=list)
    auditorium: str = "онлайн"
    week: int | None = None


@dataclass
class Source:
    name: str
    search_type: str
    query: str
    priority: int
    enabled: bool
    filial: int = 1
    kaf: Optional[int] = None
    kaf_name: str = ""
    kid: Optional[int] = None
    vak: Optional[int] = None


def load_sources():
    try:
        with open(SOURCES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [Source(**item) for item in data]
    except:
        return []


def save_sources(sources):
    with open(SOURCES_FILE, "w", encoding="utf-8") as f:
        json.dump([asdict(s) for s in sources], f, indent=4, ensure_ascii=False)


def build_url(source: Source):
    if source.search_type == "group":
        q = urllib.parse.quote_plus(source.query)
        return f"{BASE_URL}index.php?gruppa={q}&sem=0"

    if source.kaf and (source.kid or source.vak):
        filial = source.filial or 1
        kaf = source.kaf
        family = urllib.parse.quote(source.query or "", encoding="utf-8")
        kafedra = urllib.parse.quote(source.kaf_name or "", encoding="utf-8")
        if source.kid:
            return (
                f"{BASE_URL}index.php?"
                f"kid={source.kid}&vak=0&family={family}"
                f"&kaf={kaf}&kafedra={kafedra}&sem=0&filial={filial}"
            )
        return (
            f"{BASE_URL}index.php?"
            f"kid=0&vak={source.vak}&family={family}"
            f"&kaf={kaf}&kafedra={kafedra}&sem=0&filial={filial}"
        )

    q = urllib.parse.quote_plus(source.query)
    return f"{BASE_URL}index.php?family={q}&sem=0"


def _decode_schedule_html(raw: bytes) -> str:
    for enc in ("utf-8", "cp1251"):
        try:
            text = raw.decode(enc)
            if "День недели" in text or "расписание" in text.lower():
                return text
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode("utf-8", errors="replace")


def _decode_ajax_html(raw: bytes) -> str:
    for enc in ("utf-8", "cp1251"):
        try:
            text = raw.decode(enc)
            if re.search(r"[А-Яа-я]", text) or "start008" in text or "start006" in text:
                return text
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode("utf-8", errors="replace")


def _fetch_page(url: str, source: Source, use_post: bool) -> Tuple[str, int]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    }
    if use_post:
        data = {"sem": "0"}
        if source.search_type == "group":
            data["gruppa"] = source.query
        else:
            if source.kid or source.vak:
                if source.kid:
                    data["kid"] = str(source.kid)
                    data["vak"] = "0"
                else:
                    data["kid"] = "0"
                    data["vak"] = str(source.vak)
                data["family"] = source.query
                if source.kaf:
                    data["kaf"] = str(source.kaf)
                if source.kaf_name:
                    data["kafedra"] = source.kaf_name
                if source.filial:
                    data["filial"] = str(source.filial)
            else:
                data["family"] = source.query
        r = requests.post(url, data=data, timeout=15, headers=headers)
    else:
        r = requests.get(url, timeout=15, headers=headers)
    html_text = _decode_schedule_html(r.content)
    return html_text, r.status_code


def _strip_week_range(text: str, current_week: int | None):
    m = re.match(r"^(\d+)(?:\s*[-–]\s*(\d+))?\s+(.*)", text)
    if m:
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else start
        if current_week is not None and not (start <= current_week <= end):
            return False, None
        return True, m.group(3)
    return True, text


def _parse_schedule_table(soup: BeautifulSoup, source: Source):
    lessons = []

    current_week = None
    page_text = soup.get_text(" ", strip=True)
    mweek = re.search(r"идет\s+(\d+)\s+учебн", page_text, re.I)
    if mweek:
        try:
            current_week = int(mweek.group(1))
        except ValueError:
            current_week = None

    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        if len(rows) < 5:
            continue
        table_text = table.get_text()
        if "День недели" not in table_text:
            continue

        first_row_cells = rows[0].find_all(["th", "td"])
        first_row_text = " ".join(c.get_text(strip=True) for c in first_row_cells)
        if "День недели" not in first_row_text:
            continue

        if len(first_row_cells) >= 8:
            lessons = _parse_horizontal_schedule(table, source, current_week)
        else:
            lessons = _parse_vertical_schedule(table, source, current_week)

        if lessons:
            break

    return lessons


def _parse_vertical_schedule(table, source: Source, current_week: int | None):
    lessons = []
    rows = table.find_all("tr")
    current_day = ""

    for tr in rows[1:]:
        cells = tr.find_all(["th", "td"])
        if len(cells) < 2:
            continue

        if len(cells) == 3:
            current_day = cells[0].get_text(strip=True)
            pair_num = cells[1].get_text(strip=True)
            content_cell = cells[2]
        else:
            pair_num = cells[0].get_text(strip=True)
            content_cell = cells[1]

        pair_num = pair_num.replace("\n", "").strip()
        if not pair_num.isdigit():
            continue
        if len(cells) == 2 and not current_day:
            continue

        raw = content_cell.get_text(separator="\n")
        lines = [s.strip() for s in raw.split("\n") if s.strip() and s.strip() != "&nbsp;"]

        for line in lines:
            if len(line) < 5:
                continue

            if source.search_type == "teacher":
                parsed = _parse_teacher_line(line, current_week, current_day, pair_num, source)
                if parsed:
                    lessons.append(parsed)
            else:
                ok, clean = _strip_week_range(line, current_week)
                if not ok:
                    continue
                line = clean

                m = re.search(r"\((Л|П|лаб|сем)\)\s+(.+)$", line)
                if not m:
                    continue
                lesson_type = m.group(1)
                rest = line[: m.start()].strip()
                discipline = re.sub(r"^\d+(?:\s*-\s*\d+)?(?:\s*\(\d+\))?\s+", "", rest).strip()
                if not discipline:
                    discipline = rest

                after_type = m.group(2).strip()
                parts = after_type.split()
                auditorium = "онлайн"
                if parts and re.match(r"[а-яА-Я]?-?\d+[ -]?\d*", parts[-1]):
                    auditorium = parts[-1]

                lessons.append(
                    Lesson(
                        date=current_day,
                        pair=pair_num,
                        discipline=discipline,
                        type=lesson_type,
                        owner=source.query,
                        priority=source.priority,
                        auditorium=auditorium,
                        week=current_week,
                    )
                )

    return lessons


def _parse_horizontal_schedule(table, source: Source, current_week: int | None):
    lessons = []
    rows = table.find_all("tr")
    if not rows:
        return lessons

    header_row_idx = -1
    pair_numbers = []
    break_col_indices = set()

    for idx, row in enumerate(rows):
        cells = row.find_all(["th", "td"])
        if len(cells) < 10:
            continue
        if "День недели" in cells[0].get_text(strip=True):
            header_row_idx = idx
            for col_idx, cell in enumerate(cells[1:], 1):
                text = cell.get_text(strip=True).upper()
                if "ПЕРЕРЫВ" in text or "ПЕРЕ" in text:
                    pair_numbers.append("")
                    break_col_indices.add(col_idx)
                else:
                    m = re.search(r"\d+", text)
                    pair_numbers.append(m.group() if m else "")
            break

    if header_row_idx == -1:
        return lessons

    for tr in rows[header_row_idx + 1:]:
        cells = tr.find_all(["th", "td"])
        if len(cells) < 2:
            continue

        day_text = cells[0].get_text(strip=True).strip()
        if re.match(r"^\d{2}:\d{2}", day_text) or len(day_text) < 3:
            continue
        if not any(w in day_text for w in WEEKDAY_ORDER.keys()):
            continue

        for cell_idx, pair_cell in enumerate(cells[1:], 1):
            if cell_idx in break_col_indices:
                continue

            if cell_idx - 1 >= len(pair_numbers):
                break

            pair_num = pair_numbers[cell_idx - 1]
            if not pair_num or not pair_num.isdigit():
                continue

            raw_html = str(pair_cell)
            parts = re.split(r"<br\s*/?>", raw_html)
            for part in parts:
                line = BeautifulSoup(part, "html.parser").get_text(" ", strip=True)
                line = re.sub(r"\s+", " ", line).strip()
                if len(line) < 8 or "nbsp" in line.lower():
                    continue

                parsed = _parse_teacher_line(line, current_week, day_text, pair_num, source)
                if parsed:
                    lessons.append(parsed)

    return lessons


def _parse_teacher_line(line: str, current_week: Optional[int], day: str, pair: str, source: Source) -> Optional[Lesson]:
    line = line.strip()
    if not line:
        return None

    line = re.sub(r'\s+', ' ', line)

    parts = [p.strip() for p in line.split(';') if p.strip()]

    if len(parts) < 2:
        return None

    # Недели
    week_ranges = []
    if len(parts) > 0 and (parts[0].startswith('н') or re.match(r'^\d+-\d+$', parts[0])):
        m = re.match(r'^н?(\d+-\d+)$', parts[0])
        if m:
            start, end = map(int, m.group(1).split('-'))
            week_ranges.append((start, end))

    if week_ranges and current_week is not None:
        if not any(s <= current_week <= e for s, e in week_ranges):
            return None

    # Группы
    groups_set = set()
    for part in parts:
        for m in re.finditer(r'([А-Яа-я]{2,}-\d{2}-\d{2}(?:-\d)?)', part):
            g = m.group(1)
            cleaned = re.sub(r'^\d+|\*.*$', '', g).strip(' -*')
            if cleaned and len(cleaned) >= 6:
                groups_set.add(cleaned)

    # Тип
    lesson_type = "?"
    for part in parts:
        m = re.search(r'\(([А-Яа-яЁёA-Za-z?]{1,6})\)', part, re.I)
        if m:
            lesson_type = m.group(1).upper()
            break

    # Аудитория (из текста убираем найденные группы, чтобы не путать с корпусом/аудиторией)
    def _strip_groups(text: str) -> str:
        t = text
        for g in sorted(groups_set, key=len, reverse=True):
            t = t.replace(g, " ")
        return re.sub(r"\s+", " ", t).strip()

    auditorium = "онлайн"
    for part in parts[2:]:
        clean = re.sub(r"\d{4,6}|\([А-Яа-яЁё]+\)", "", part).strip()
        clean = _strip_groups(clean)
        if clean:
            if any(w in clean.lower() for w in ["онлайн", "online", "a-on-line", "дист"]):
                auditorium = "онлайн"
            else:
                m_aud = re.search(
                    r"([а-яА-ЯЁё]\s*-\s*\d+(?:-\d+)?|\d{3,4})",
                    clean,
                )
                if m_aud:
                    auditorium = m_aud.group(1).replace(" ", "")
                    break

    # Discipline — здесь критический блок
    discipline = ""
    if groups_set:
        group_str = ", ".join(sorted(groups_set))
        discipline = group_str
        if lesson_type != "?":
            discipline += f" ({lesson_type})"

    if not discipline:
        return None

    return Lesson(
        date=day,
        pair=pair,
        discipline=discipline,
        type=lesson_type,
        owner=source.query,
        priority=source.priority,
        groups=list(groups_set),
        auditorium=auditorium,
        week=current_week,
    )

def fetch_schedule(source: Source):
    if source.search_type == "teacher" and (source.kid or source.vak):
        try:
            url = build_url(source)
            html_text, status = _fetch_page(url, source, use_post=False)
            if "День недели" in html_text:
                soup = BeautifulSoup(html_text, "html.parser")
                lessons = _parse_schedule_table(soup, source)
            else:
                lessons = []
        except Exception:
            lessons = []
            html_text = None
    else:
        url = build_url(source)

        html_text = None
        try:
            html_text, status = _fetch_page(url, source, use_post=False)
        except Exception:
            html_text = None

        if html_text:
            soup = BeautifulSoup(html_text, "html.parser")
            lessons = _parse_schedule_table(soup, source)
            if not lessons:
                try:
                    html_text, status = _fetch_page(f"{BASE_URL}index.php", source, use_post=True)
                    soup = BeautifulSoup(html_text, "html.parser")
                    lessons = _parse_schedule_table(soup, source)
                except Exception:
                    lessons = []
        else:
            lessons = []

    lessons = compact_consecutive_pairs(lessons)
    return lessons


def compact_consecutive_pairs(lessons: List[Lesson]) -> List[Lesson]:
    if not lessons:
        return lessons

    lessons.sort(
        key=lambda l: (
            WEEKDAY_ORDER.get(l.date.strip(), 99),
            int(l.pair.split("-")[0] if "-" in l.pair else l.pair or 999),
        )
    )

    compacted = []
    current = None

    for lesson in lessons:
        if current is not None:
            same_day = current.date.strip() == lesson.date.strip()
            same_disc = current.discipline == lesson.discipline
            same_type = current.type == lesson.type
            same_owner = current.owner == lesson.owner
            same_groups = current.groups == lesson.groups
            same_aud = current.auditorium == lesson.auditorium

            prev_last = int(current.pair.split("-")[-1]) if "-" in current.pair else int(current.pair)
            next_first = int(lesson.pair.split("-")[0]) if "-" in lesson.pair else int(lesson.pair)

            consecutive = next_first == prev_last + 1

            if same_day and same_disc and same_type and same_owner and same_groups and same_aud and consecutive:
                # Сливаем пары, но НЕ дублируем discipline
                if "-" in current.pair:
                    start, _ = current.pair.split("-")
                    current.pair = f"{start}-{lesson.pair}"
                else:
                    current.pair = f"{current.pair}-{lesson.pair}"
                continue

        if current is not None:
            compacted.append(current)

        current = lesson

    if current is not None:
        compacted.append(current)

    return compacted


def merge_sources(sources):
    result: Dict[Tuple, Lesson] = {}
    conflicts: Dict[Tuple, List[Lesson]] = {}

    active = [s for s in sources if s.enabled]

    if not active:
        return [], {}

    # Меньшее число приоритета — выше приоритет (источник обрабатывается раньше и «занимает» слот).
    active_sorted = sorted(
        active,
        key=lambda s: (
            s.priority,
            0 if s.search_type == "teacher" else 1,
            s.name.lower(),
        ),
    )

    for source in active_sorted:
        lessons = fetch_schedule(source)

        for lesson in lessons:
            key = (lesson.date, lesson.pair, lesson.owner) if source.search_type == "teacher" else (lesson.date, lesson.pair)

            if key not in result:
                result[key] = lesson
            else:
                if key not in conflicts:
                    conflicts[key] = [result[key]]
                conflicts[key].append(lesson)

    final_lessons = list(result.values())

    final_lessons.sort(
        key=lambda l: (
            WEEKDAY_ORDER.get(l.date.strip(), 99),
            int(l.pair.split("-")[0]) if "-" in l.pair else int(l.pair or 99),
        )
    )

    return final_lessons, conflicts


class LoadThread(QThread):
    finished_signal = Signal(list, dict)

    def __init__(self, sources):
        super().__init__()
        self.sources = sources

    def run(self):
        lessons, conflicts = merge_sources(self.sources)
        self.finished_signal.emit(lessons, conflicts)


class ConflictDialog(QDialog):
    def __init__(self, conflicts):
        super().__init__()
        self.setWindowTitle("Конфликты расписания")
        self.resize(500, 400)
        layout = QVBoxLayout()
        if not conflicts:
            layout.addWidget(QLabel("Конфликтов не найдено"))
        else:
            for key, lessons_list in conflicts.items():
                date = key[0]
                pair = key[1] if len(key) > 1 else "?"
                owner_info = f" — {key[2]}" if len(key) > 2 else ""
                layout.addWidget(QLabel(f"<b>{date} | Пара {pair}{owner_info}</b>"))
                for lesson in lessons_list:
                    groups_str = ", ".join(lesson.groups) if lesson.groups else ""
                    aud_str = lesson.auditorium
                    layout.addWidget(
                        QLabel(
                            f"  • {lesson.discipline} ({lesson.type}) — {lesson.owner} {groups_str} {aud_str}"
                        )
                    )
                layout.addSpacing(10)
        self.setLayout(layout)


class AddSourceDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Добавить группу")
        layout = QFormLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Например, БНИи-22-01")
        self.name_input.setSizePolicy(
            QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed
        )

        self.priority_input = QSpinBox()
        self.priority_input.setRange(1, 100)
        self.priority_input.setValue(1)
        self.priority_input.setToolTip(
            "1 — наивысший приоритет. При совпадении слота в расписании "
            "раньше учитывается источник с меньшим числом."
        )

        layout.addRow("Название группы:", self.name_input)
        layout.addRow("Приоритет:", self.priority_input)

        btn = QPushButton("Добавить")
        btn.clicked.connect(self._try_accept)
        layout.addRow(btn)

        QTimer.singleShot(0, self._fit_size)

    def _fit_size(self) -> None:
        fm = self.name_input.fontMetrics()
        self.name_input.setMinimumWidth(
            max(fm.horizontalAdvance(self.name_input.placeholderText()) + 48, 240)
        )
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def _try_accept(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Проверка", "Введите название группы.")
            return
        self.accept()

    def get_source(self):
        name = self.name_input.text().strip()
        return Source(
            name=name,
            search_type="group",
            query=name,
            priority=self.priority_input.value(),
            enabled=True,
        )


class AddTeacherSourceDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Добавить преподавателя")

        self._result_source: Optional[Source] = None

        layout = QFormLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.filial_box = QComboBox()
        for title, fid in FILIAL_OPTIONS:
            self.filial_box.addItem(title, fid)
        _combo_fit_contents(self.filial_box)
        self.filial_box.setToolTip(
            "После выбора филиала список кафедр обновляется автоматически."
        )
        layout.addRow("Филиал:", self.filial_box)

        self.kaf_box = QComboBox()
        self.kaf_box.setEnabled(False)
        _combo_fit_contents(self.kaf_box)
        self.kaf_box.setToolTip(
            "После выбора кафедры список преподавателей подгружается автоматически."
        )
        layout.addRow("Кафедра:", self.kaf_box)

        self.teacher_box = QComboBox()
        self.teacher_box.setEnabled(False)
        _combo_fit_contents(self.teacher_box)
        layout.addRow("Преподаватель:", self.teacher_box)

        self.priority_input = QSpinBox()
        self.priority_input.setRange(1, 100)
        self.priority_input.setValue(1)
        self.priority_input.setToolTip(
            "1 — наивысший приоритет. При конфликте слотов раньше учитывается источник с меньшим числом."
        )
        layout.addRow("Приоритет:", self.priority_input)

        btn = QPushButton("Добавить")
        btn.clicked.connect(self.accept)
        layout.addRow(btn)

        self.filial_box.currentIndexChanged.connect(self._on_filial_changed)
        self.kaf_box.currentIndexChanged.connect(self._on_kaf_changed)
        self.setMinimumWidth(280)
        QTimer.singleShot(0, self.load_kafedras)

    def _fit_size(self) -> None:
        for box in (self.filial_box, self.kaf_box, self.teacher_box):
            box.updateGeometry()
        fm = self.fontMetrics()
        max_text_w = 0
        for box in (self.filial_box, self.kaf_box, self.teacher_box):
            for i in range(box.count()):
                max_text_w = max(max_text_w, fm.horizontalAdvance(box.itemText(i)))
        max_text_w += 64
        self.adjustSize()
        w = max(self.sizeHint().width(), max_text_w + 132)
        w = min(max(w, 280), 960)
        h = self.sizeHint().height()
        self.setFixedSize(w, h)

    def _on_filial_changed(self, _idx: int) -> None:
        self.kaf_box.blockSignals(True)
        self.kaf_box.clear()
        self.kaf_box.setEnabled(False)
        self.kaf_box.blockSignals(False)
        self.teacher_box.blockSignals(True)
        self.teacher_box.clear()
        self.teacher_box.setEnabled(False)
        self.teacher_box.blockSignals(False)
        self.load_kafedras()

    def _on_kaf_changed(self, idx: int) -> None:
        if idx < 0:
            return
        if not self.kaf_box.currentData():
            self.teacher_box.blockSignals(True)
            self.teacher_box.clear()
            self.teacher_box.setEnabled(False)
            self.teacher_box.blockSignals(False)
            return
        self.load_teachers()

    def _post_ajax(self, payload: str) -> str:
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": f"{BASE_URL}index.php",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
            "X-Requested-With": "XMLHttpRequest",
            "Origin": "https://raspisanie.rusoil.net",
            "Host": "raspisanie.rusoil.net",
        }

        try:
            SESSION.get(f"{BASE_URL}index.php", timeout=8)
        except Exception:
            pass

        last_raw = None
        last_status = None
        last_headers = None
        last_text = None
        last_exc = None

        for enc in (None, "cp1251", "utf-8"):
            try:
                if enc is None:
                    data_to_send = payload
                    hdrs = headers.copy()
                    hdrs["Content-Type"] = "application/x-www-form-urlencoded"
                else:
                    data_to_send = payload.encode(enc, errors="ignore")
                    hdrs = headers.copy()
                    hdrs["Content-Type"] = (
                        "application/x-www-form-urlencoded; charset=windows-1251"
                        if enc == "cp1251"
                        else "application/x-www-form-urlencoded; charset=utf-8"
                    )

                r = SESSION.post(
                    f"{BASE_URL}Ajaxm.php",
                    data=data_to_send,
                    headers=hdrs,
                    timeout=15,
                    allow_redirects=True,
                )
                last_raw = r.content
                last_status = getattr(r, "status_code", None)
                last_headers = dict(getattr(r, "headers", {}) or {})
                text = _decode_ajax_html(r.content)
                if ("start006" in text) or ("start008" in text) or ("<select" in text.lower()):
                    return text
                last_text = text
            except Exception as e:
                last_exc = e

        if last_raw is None or len(last_raw) == 0:
            try:
                SESSION.get(f"{BASE_URL}index.php", timeout=8)
                r = SESSION.post(
                    f"{BASE_URL}Ajaxm.php", data=payload, headers=headers, timeout=15
                )
                last_raw = r.content
                last_status = getattr(r, "status_code", None)
                last_headers = dict(getattr(r, "headers", {}) or {})
                last_text = _decode_ajax_html(r.content)
            except Exception:
                pass

        if last_text is not None:
            return last_text

        try:
            r = SESSION.post(
                f"{BASE_URL}Ajaxm.php",
                data=payload.encode("utf-8", errors="ignore"),
                headers=headers,
                timeout=15,
            )
            return _decode_ajax_html(r.content)
        except Exception:
            if last_exc:
                raise last_exc
            raise

    def load_kafedras(self):
        self.kaf_box.blockSignals(True)
        self.kaf_box.clear()
        self.kaf_box.setEnabled(False)
        self.teacher_box.blockSignals(True)
        self.teacher_box.clear()
        self.teacher_box.setEnabled(False)
        self.teacher_box.blockSignals(False)

        filial = int(self.filial_box.currentData() or 1)

        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
                "Referer": f"{BASE_URL}index.php",
            }
            r = requests.get(f"{BASE_URL}index.php?filial={filial}", headers=headers, timeout=15)
            r.raise_for_status()
            page_html = _decode_ajax_html(r.content)
        except Exception as e:
            self.kaf_box.blockSignals(False)
            QMessageBox.critical(self, "Ошибка", f"Не удалось получить страницу с кафедрами:\n{e}")
            return

        raw = html.unescape(page_html)
        soup = BeautifulSoup(raw, "html.parser")
        select = soup.find("select", id="rfio")
        if not select:
            select = soup.find("select", id=lambda v: v and "rfio" in v.lower())
        container = None
        if select and not select.find_all("option"):
            container = select.parent
        if not select:
            container = soup.find(id="slov_kafedr")
            if container:
                select = container.find("select")
        options = []
        if container:
            options = container.find_all("option")
        elif select:
            options = select.find_all("option")
        if not options:
            self.kaf_box.blockSignals(False)
            QMessageBox.critical(
                self,
                "Ошибка",
                "Не удалось найти элемент с кафедрами на странице.",
            )
            return
        for opt in options:
            value = opt.get("value")
            title = opt.get_text(separator=" ", strip=True)
            try:
                title = title.encode("latin1").decode("cp1251")
            except Exception:
                pass
            if not value or value == "0":
                continue
            try:
                kaf_id = int(value)
            except ValueError:
                continue
            self.kaf_box.addItem(title, kaf_id)

        if self.kaf_box.count() == 0:
            self.kaf_box.blockSignals(False)
            QMessageBox.warning(self, "Пусто", "Кафедры не найдены на странице.")
            return
        self.kaf_box.setEnabled(True)
        self.kaf_box.blockSignals(False)
        QTimer.singleShot(0, self._fit_size)

    def load_teachers(self):
        self.teacher_box.blockSignals(True)
        self.teacher_box.clear()
        self.teacher_box.setEnabled(False)
        self.teacher_box.blockSignals(False)

        if not self.kaf_box.currentData():
            QMessageBox.warning(self, "Ошибка", "Выберите кафедру.")
            return

        filial = int(self.filial_box.currentData() or 1)
        kaf_id = int(self.kaf_box.currentData())

        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
                "Referer": f"{BASE_URL}index.php",
            }
            r = requests.get(
                f"{BASE_URL}index.php?kaf={kaf_id}&filial={filial}", headers=headers, timeout=15
            )
            r.raise_for_status()
            page_html = _decode_ajax_html(r.content)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось получить страницу преподавателей:\n{e}")
            return

        self.teacher_box.blockSignals(True)

        raw = html.unescape(page_html)
        soup = BeautifulSoup(raw, "html.parser")
        select = soup.find("select", id="kadrvak")
        if not select:
            candidates = soup.find_all("select")
            for cand in candidates:
                opts = cand.find_all("option")
                for o in opts:
                    if "@" in (o.get("value") or ""):
                        select = cand
                        break
                if select:
                    break
        container = None
        options = []
        if select:
            options = select.find_all("option")
            if not options:
                container = select.parent
        if container:
            options = container.find_all("option")
        if not options:
            self.teacher_box.blockSignals(False)
            QMessageBox.critical(self, "Ошибка", "Не удалось найти список преподавателей на странице.")
            return

        teachers_added = 0
        for opt in options:
            value = opt.get("value") or ""
            fio_parts = [t for t in opt.contents if isinstance(t, str)]
            fio = "".join(fio_parts).strip()
            fio = fio.replace("\xa0", " ").strip()

            if value != "0" and fio and len(fio) > 3:
                names = list(re.finditer(r"[А-Я][а-я]+ [А-Я]\.[А-Я]\.", fio))
                if len(names) > 1:
                    id_tokens = re.findall(r"\d+@\d+@", value)
                    if not id_tokens:
                        id_tokens = [value]
                    for idx, m in enumerate(names):
                        single_fio = m.group().strip()
                        if not single_fio:
                            continue
                        try:
                            single_fio = single_fio.encode("latin1").decode("cp1251")
                        except Exception:
                            pass
                        tok = id_tokens[idx] if idx < len(id_tokens) else id_tokens[0]
                        parts_val = tok.split("@")
                        if len(parts_val) >= 2:
                            try:
                                vak_flag = int(parts_val[0])
                                tid = int(parts_val[1])
                                self.teacher_box.addItem(single_fio, (vak_flag, tid))
                                teachers_added += 1
                            except ValueError:
                                pass
                    continue

            try:
                fio = fio.encode("latin1").decode("cp1251")
            except Exception:
                pass

            if value == "0" or not fio or len(fio) < 2:
                continue

            parts_val = value.split("@")
            if len(parts_val) < 2:
                continue

            try:
                vak_flag = int(parts_val[0])
                tid = int(parts_val[1])
            except ValueError:
                continue

            self.teacher_box.addItem(fio, (vak_flag, tid))
            teachers_added += 1

        if self.teacher_box.count() == 0:
            self.teacher_box.blockSignals(False)
            QMessageBox.critical(
                self,
                "Пусто",
                f"Преподаватели не найдены (обработано {teachers_added} опций).",
            )
            return
        self.teacher_box.setEnabled(True)
        self.teacher_box.blockSignals(False)
        QTimer.singleShot(0, self._fit_size)

    def accept(self):
        if not self.teacher_box.currentData():
            QMessageBox.warning(self, "Ошибка", "Выберите преподавателя.")
            return

        filial = int(self.filial_box.currentData() or 1)
        kaf_id = int(self.kaf_box.currentData())
        kaf_name = self.kaf_box.currentText()

        vak_flag, tid = self.teacher_box.currentData()
        fio = self.teacher_box.currentText()

        kid = tid if vak_flag == 0 else None
        vak = tid if vak_flag == 1 else None

        self._result_source = Source(
            name=f"{fio} ({kaf_name})",
            search_type="teacher",
            query=fio,
            priority=self.priority_input.value(),
            enabled=True,
            filial=filial,
            kaf=kaf_id,
            kaf_name=kaf_name,
            kid=kid,
            vak=vak,
        )

        super().accept()

    def get_source(self) -> Optional[Source]:
        return self._result_source


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Расписание УГНТУ")
        self.resize(1100, 700)

        self.sources = load_sources()

        if not self.sources:
            self.sources = [
                Source("БНИ-22-01", "group", "БНИ-22-01", 10, True),
                Source("ИУ-21-1", "group", "ИУ-21-1", 8, True),
            ]
            save_sources(self.sources)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.schedule_tab = QWidget()
        self.sources_tab = QWidget()

        self.tabs.addTab(self.schedule_tab, "Расписание")
        self.tabs.addTab(self.sources_tab, "Источники")

        self.init_schedule_tab()
        self.init_sources_tab()

    # --------------------------------------------------

    def get_lesson_date(self, week_number, weekday):

        if week_number is None:
            return ""

        today = date.today()

        year = today.year
        if today.month < 9:
            year -= 1

        start = date(year, 9, 1)

        weekday_index = WEEKDAY_ORDER.get(weekday.strip(), None)

        if weekday_index is None:
            return ""

        delta_days = (week_number - 1) * 7 + (weekday_index - 1)

        lesson_date = start + timedelta(days=delta_days)

        return lesson_date.strftime("%d.%m")

    # --------------------------------------------------

    def init_schedule_tab(self):

        layout = QVBoxLayout(self.schedule_tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        self.schedule_stack = QStackedWidget()

        schedule_page = QWidget()
        schedule_layout = QVBoxLayout(schedule_page)
        schedule_layout.setContentsMargins(0, 0, 0, 0)
        schedule_layout.setSpacing(16)

        self.load_btn = QPushButton("Сформировать расписание")
        self.load_btn.setObjectName("btnPrimary")
        self.load_btn.clicked.connect(self.load_schedule)
        self.load_btn.setMinimumHeight(44)
        self.load_btn.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        schedule_layout.addWidget(
            self.load_btn, alignment=Qt.AlignmentFlag.AlignHCenter
        )

        self.table = QTableWidget()

        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Дата и день недели",
            "Номер пары",
            "Дисциплина",
            "Аудитория",
            "Источник",
        ])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)

        _vh = self.table.verticalHeader()
        _row_h = max(_vh.defaultSectionSize(), self.table.fontMetrics().height() + 8)
        _vh.setDefaultSectionSize(_row_h + 3)

        schedule_layout.addWidget(self.table, stretch=1)

        self.schedule_stack.addWidget(schedule_page)

        # страница конфликтов
        conflict_page = QWidget()
        conflict_layout = QVBoxLayout(conflict_page)
        conflict_layout.setContentsMargins(0, 0, 0, 0)
        conflict_layout.setSpacing(14)

        self.conflict_back_btn = QPushButton("← Назад к расписанию")
        self.conflict_back_btn.clicked.connect(
            lambda: self.schedule_stack.setCurrentIndex(0)
        )
        self.conflict_back_btn.setMaximumWidth(280)
        conflict_layout.addWidget(self.conflict_back_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        self.conflict_scroll = QScrollArea()
        self.conflict_scroll.setWidgetResizable(True)

        self.conflict_container = QFrame()
        self.conflict_container.setLayout(QVBoxLayout())
        self.conflict_container.layout().setContentsMargins(12, 8, 12, 12)

        self.conflict_scroll.setWidget(self.conflict_container)

        conflict_layout.addWidget(self.conflict_scroll)

        self.schedule_stack.addWidget(conflict_page)

        layout.addWidget(self.schedule_stack)

    # --------------------------------------------------

    def load_schedule(self):

        if not any(s.enabled for s in self.sources):
            QMessageBox.warning(
                self,
                "Ошибка",
                "Включите хотя бы один источник."
            )
            return

        self.load_btn.setEnabled(False)
        self.load_btn.setText("Загрузка…")

        self.thread = LoadThread(self.sources)
        self.thread.finished_signal.connect(self.display_schedule)
        self.thread.start()

    # --------------------------------------------------

    def display_schedule(self, lessons, conflicts):

        self.table.setRowCount(0)

        if not lessons:

            self.table.setRowCount(1)
            self.table.setSpan(0, 0, 1, 5)
            self.table.setItem(0, 0, QTableWidgetItem("Занятия не найдены"))

        else:

            def sort_key(lesson):

                day = (lesson.date or "").strip()

                day_key = WEEKDAY_ORDER.get(day, 99)

                try:
                    pair_num = int(
                        lesson.pair.split("-")[0]
                        if "-" in lesson.pair
                        else lesson.pair or 999
                    )
                except:
                    pair_num = 99

                return (day_key, pair_num, lesson.discipline)

            for lesson in sorted(lessons, key=sort_key):

                row = self.table.rowCount()
                self.table.insertRow(row)

                discipline = lesson.discipline.strip() if lesson.discipline else "(занятие)"

                aud = lesson.auditorium.strip() if lesson.auditorium else "онлайн"

                if aud.lower() in ["online", "a-on-line", ""]:
                    aud = "онлайн"

                week = getattr(lesson, "week", None)

                lesson_date = self.get_lesson_date(week, lesson.date)
                day_name = (lesson.date or "").strip()
                if lesson_date and day_name:
                    date_day = f"{lesson_date} · {day_name}"
                elif day_name:
                    date_day = day_name
                else:
                    date_day = lesson_date or "—"

                self.table.setItem(row, 0, QTableWidgetItem(date_day))
                self.table.setItem(row, 1, QTableWidgetItem(lesson.pair))
                self.table.setItem(row, 2, QTableWidgetItem(discipline))
                self.table.setItem(row, 3, QTableWidgetItem(aud))
                self.table.setItem(row, 4, QTableWidgetItem(lesson.owner))

        # ---------- конфликты ----------

        if conflicts:

            layout = self.conflict_container.layout()

            while layout.count():

                item = layout.takeAt(0)

                if item.widget():
                    item.widget().deleteLater()

            for key, lessons_list in conflicts.items():

                date = key[0]
                pair = key[1] if len(key) > 1 else "?"

                owner_info = f" — {key[2]}" if len(key) > 2 else ""

                layout.addWidget(
                    QLabel(f"<b>{date} | Пара {pair}{owner_info}</b>")
                )

                for lesson in lessons_list:

                    aud_str = (
                        lesson.auditorium
                        if lesson.auditorium != "онлайн"
                        else "онлайн"
                    )

                    layout.addWidget(
                        QLabel(
                            f"  • {lesson.discipline} — {lesson.owner} {aud_str}"
                        )
                    )

                layout.addSpacing(12)

            self.schedule_stack.setCurrentIndex(1)

        else:
            self.schedule_stack.setCurrentIndex(0)

        self.load_btn.setEnabled(True)
        self.load_btn.setText("Сформировать расписание")

    # --------------------------------------------------

    def init_sources_tab(self):

        layout = QVBoxLayout(self.sources_tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(0)

        sources_layout = QHBoxLayout()
        sources_layout.setSpacing(20)

        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(0)

        add_group_btn = QPushButton("Добавить группу")
        add_group_btn.clicked.connect(self.add_group_source)

        add_teacher_btn = QPushButton("Добавить преподавателя")
        add_teacher_btn.clicked.connect(self.add_teacher_source)

        del_btn = QPushButton("Удалить")
        del_btn.setObjectName("btnDanger")
        del_btn.clicked.connect(self.delete_source)

        for b in (add_group_btn, add_teacher_btn, del_btn):
            b.setMinimumWidth(212)
        btn_layout.addWidget(add_group_btn)
        btn_layout.addSpacing(20)
        btn_layout.addWidget(add_teacher_btn)
        btn_layout.addSpacing(28)
        btn_layout.addWidget(del_btn)
        btn_layout.addStretch()

        sources_layout.addLayout(btn_layout)

        self.sources_list = QListWidget()
        self.sources_list.itemChanged.connect(self.on_source_changed)

        sources_layout.addWidget(self.sources_list, stretch=1)

        layout.addLayout(sources_layout)

        self.refresh_sources()

    # --------------------------------------------------

    def refresh_sources(self):

        self.sources_list.blockSignals(True)
        self.sources_list.clear()

        order = sorted(
            range(len(self.sources)),
            key=lambda i: (self.sources[i].priority, i),
        )

        for idx in order:

            s = self.sources[idx]

            item = QListWidgetItem(
                f"{s.name} | "
                f"{'Группа' if s.search_type == 'group' else 'Преподаватель'} | "
                f"приоритет {s.priority}"
            )

            item.setCheckState(Qt.Checked if s.enabled else Qt.Unchecked)
            item.setData(Qt.UserRole, idx)

            self.sources_list.addItem(item)

        self.sources_list.blockSignals(False)

    # --------------------------------------------------

    def add_group_source(self):

        dlg = AddSourceDialog()

        if dlg.exec() == QDialog.DialogCode.Accepted:

            new_source = dlg.get_source()

            if new_source and new_source.name:

                self.sources.append(new_source)

                save_sources(self.sources)

                self.refresh_sources()

    # --------------------------------------------------

    def add_teacher_source(self):

        dlg = AddTeacherSourceDialog()

        if dlg.exec() == QDialog.DialogCode.Accepted:

            new_source = dlg.get_source()

            if new_source is not None:

                self.sources.append(new_source)

                save_sources(self.sources)

                self.refresh_sources()

    # --------------------------------------------------

    def on_source_changed(self, item):

        idx = item.data(Qt.UserRole)

        if isinstance(idx, int) and 0 <= idx < len(self.sources):

            self.sources[idx].enabled = item.checkState() == Qt.Checked

            save_sources(self.sources)

    # --------------------------------------------------

    def delete_source(self):

        item = self.sources_list.currentItem()

        if item is None:
            return

        idx = item.data(Qt.UserRole)

        if not isinstance(idx, int) or idx < 0 or idx >= len(self.sources):
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Удалить этот источник?"
        )

        if reply == QMessageBox.StandardButton.Yes:

            self.sources.pop(idx)

            save_sources(self.sources)

            self.refresh_sources()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLESHEET)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
