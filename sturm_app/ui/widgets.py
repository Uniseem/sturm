from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget


def make_section_badge(text: str, parent: QWidget | None = None, *, inverted: bool = False) -> QFrame:
    badge = QFrame(parent)
    badge.setObjectName("sectionBadgeInverted" if inverted else "sectionBadge")
    layout = QHBoxLayout(badge)
    layout.setContentsMargins(14, 6, 16, 6)
    layout.setSpacing(8)

    dot = QLabel(badge)
    dot.setObjectName("sectionBadgeDot")
    label = QLabel(text.upper(), badge)
    label.setObjectName("sectionBadgeTextInverted" if inverted else "sectionBadgeText")
    layout.addWidget(dot, 0, Qt.AlignVCenter)
    layout.addWidget(label, 0, Qt.AlignVCenter)
    return badge


def make_hero_badge(text: str, parent: QWidget | None = None) -> QFrame:
    badge = QFrame(parent)
    badge.setObjectName("heroBadge")
    layout = QHBoxLayout(badge)
    layout.setContentsMargins(14, 6, 16, 6)
    layout.setSpacing(8)

    dot = QLabel(badge)
    dot.setObjectName("heroBadgeDot")
    label = QLabel(text.upper(), badge)
    label.setObjectName("heroBadgeText")
    layout.addWidget(dot, 0, Qt.AlignVCenter)
    layout.addWidget(label, 0, Qt.AlignVCenter)
    return badge


def make_title_row(parent: QWidget | None = None) -> QHBoxLayout:
    row = QHBoxLayout()
    row.setSpacing(6)
    title = QLabel("Sturm", parent)
    title.setObjectName("title")
    accent = QLabel("Lab", parent)
    accent.setObjectName("titleAccent")
    row.addWidget(title, 0, Qt.AlignBottom)
    row.addWidget(accent, 0, Qt.AlignBottom)
    row.addStretch(1)
    return row
