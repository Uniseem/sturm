"""Minimalist Modern design tokens and Qt stylesheets for Sturm Lab."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DesignTokens:
    background: str = "#FAFAFA"
    foreground: str = "#0F172A"
    muted: str = "#F1F5F9"
    muted_foreground: str = "#64748B"
    accent: str = "#0052FF"
    accent_secondary: str = "#4D7CFF"
    accent_foreground: str = "#FFFFFF"
    border: str = "#E2E8F0"
    card: str = "#FFFFFF"
    ring: str = "#0052FF"
    success_bg: str = "#ECFDF5"
    success_border: str = "#A7F3D0"
    success_text: str = "#14532D"
    error_bg: str = "#FFF1F2"
    error_border: str = "#FECDD3"
    error_text: str = "#881337"

    font_display: str = '"Calistoga", "Georgia", "Times New Roman", serif'
    font_ui: str = '"Inter", "Segoe UI", "Microsoft YaHei UI", sans-serif'
    font_mono: str = '"JetBrains Mono", "Cascadia Mono", "Consolas", monospace'


TOKENS = DesignTokens()


def accent_gradient_horizontal() -> str:
    t = TOKENS
    return (
        f"qlineargradient(x1:0, y1:0, x2:1, y2:0, "
        f"stop:0 {t.accent}, stop:1 {t.accent_secondary})"
    )


def accent_gradient_diagonal() -> str:
    t = TOKENS
    return (
        f"qlineargradient(x1:0, y1:0, x2:1, y2:1, "
        f"stop:0 {t.accent}, stop:1 {t.accent_secondary})"
    )


def build_app_stylesheet() -> str:
    t = TOKENS
    grad = accent_gradient_horizontal()
    return f"""
    QWidget#RootWindow {{
        background: {t.background};
        color: {t.foreground};
        font-family: {t.font_ui};
        font-size: 13px;
    }}

    QFrame#hero {{
        background: {t.card};
        border: 1px solid {t.border};
        border-radius: 16px;
    }}

    QLabel#heroBadgeDot {{
        background: {t.accent};
        border-radius: 4px;
        min-width: 8px;
        max-width: 8px;
        min-height: 8px;
        max-height: 8px;
    }}

    QFrame#heroBadge {{
        background: rgba(0, 82, 255, 0.05);
        border: 1px solid rgba(0, 82, 255, 0.30);
        border-radius: 999px;
    }}

    QLabel#heroBadgeText {{
        color: {t.accent};
        font-family: {t.font_mono};
        font-size: 11px;
        letter-spacing: 1.6px;
    }}

    QLabel#title {{
        font-family: {t.font_display};
        font-size: 30px;
        color: {t.foreground};
        letter-spacing: -0.4px;
    }}

    QLabel#titleAccent {{
        font-family: {t.font_display};
        font-size: 30px;
        color: {t.accent};
        letter-spacing: -0.4px;
    }}

    QLabel#subtitle {{
        color: {t.muted_foreground};
        font-size: 14px;
        line-height: 1.5;
    }}

    QProgressBar#statusBar {{
        background: {t.muted};
        border: 1px solid {t.border};
        border-radius: 12px;
        color: {t.foreground};
        padding: 2px;
        min-height: 24px;
        text-align: center;
        font-weight: 600;
    }}

    QProgressBar#statusBar::chunk {{
        background: {grad};
        border-radius: 10px;
    }}

    QFrame#panel {{
        background: {t.card};
        border: 1px solid {t.border};
        border-radius: 16px;
    }}

    QFrame#invertedPanel {{
        background: {t.foreground};
        border: 1px solid {t.foreground};
        border-radius: 16px;
    }}

    QFrame#sectionBadge {{
        background: rgba(0, 82, 255, 0.05);
        border: 1px solid rgba(0, 82, 255, 0.28);
        border-radius: 999px;
    }}

    QLabel#sectionBadgeDot {{
        background: {t.accent};
        border-radius: 4px;
        min-width: 8px;
        max-width: 8px;
        min-height: 8px;
        max-height: 8px;
    }}

    QLabel#sectionBadgeText {{
        color: {t.accent};
        font-family: {t.font_mono};
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 1.4px;
    }}

    QPushButton#btnPrimary {{
        background: {grad};
        color: {t.accent_foreground};
        border: none;
        border-radius: 12px;
        padding: 10px 22px;
        font-weight: 600;
        min-height: 44px;
    }}

    QPushButton#btnPrimary:hover {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1A66FF, stop:1 #5C8AFF);
    }}

    QPushButton#btnPrimary:pressed {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0046E0, stop:1 #3D6AF0);
    }}

    QPushButton#btnPrimary:disabled {{
        background: #BFDBFE;
        color: #EFF6FF;
    }}

    QPushButton#btnSecondary {{
        background: transparent;
        border: 1px solid {t.border};
        border-radius: 12px;
        color: {t.foreground};
        padding: 8px 18px;
        font-weight: 500;
        min-height: 40px;
    }}

    QPushButton#btnSecondary:hover {{
        background: {t.muted};
        border-color: rgba(0, 82, 255, 0.30);
    }}

    QPushButton#btnGhost {{
        background: transparent;
        border: 1px solid {t.border};
        border-radius: 10px;
        color: {t.muted_foreground};
        padding: 6px 14px;
        font-size: 12px;
        font-weight: 500;
    }}

    QPushButton#btnGhost:hover {{
        background: {t.muted};
        color: {t.foreground};
        border-color: rgba(0, 82, 255, 0.25);
    }}

    QTextEdit, QTextBrowser#roots {{
        background: {t.muted};
        border: 1px solid {t.border};
        border-radius: 12px;
        padding: 12px;
        color: {t.foreground};
        selection-background-color: rgba(0, 82, 255, 0.18);
    }}

    QTextEdit:focus {{
        border: 1px solid {t.accent};
    }}

    QLabel#latex {{
        background: {t.muted};
        border: 1px solid {t.border};
        border-radius: 12px;
        padding: 10px;
        color: {t.muted_foreground};
    }}

    QLabel#plot {{
        background: {t.muted};
        border: 1px solid {t.border};
        border-radius: 12px;
        padding: 2px;
    }}

    QFrame#metric {{
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 12px;
    }}

    QLabel#metricCap {{
        color: rgba(255, 255, 255, 0.62);
        font-family: {t.font_mono};
        font-size: 10px;
        font-weight: 500;
        letter-spacing: 1.2px;
    }}

    QLabel#metricVal {{
        color: #FFFFFF;
        font-size: 14px;
        font-weight: 500;
    }}

    QFrame#sectionBadgeInverted {{
        background: rgba(0, 82, 255, 0.14);
        border: 1px solid rgba(77, 124, 255, 0.45);
        border-radius: 999px;
    }}

    QLabel#sectionBadgeTextInverted {{
        color: #93B4FF;
        font-family: {t.font_mono};
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 1.4px;
    }}

    QFrame#overlayBox {{
        background: transparent;
    }}
    """


def progress_style_ready() -> str:
    t = TOKENS
    return f"""
    QProgressBar#statusBar {{
        background: {t.success_bg};
        border: 1px solid {t.success_border};
        border-radius: 12px;
        color: {t.success_text};
        padding: 2px;
        min-height: 24px;
        text-align: center;
        font-weight: 600;
    }}
    QProgressBar#statusBar::chunk {{
        background: #22C55E;
        border-radius: 10px;
    }}
    """


def progress_style_running() -> str:
    grad = accent_gradient_horizontal()
    t = TOKENS
    return f"""
    QProgressBar#statusBar {{
        background: {t.muted};
        border: 1px solid {t.border};
        border-radius: 12px;
        color: {t.foreground};
        padding: 2px;
        min-height: 24px;
        text-align: center;
        font-weight: 600;
    }}
    QProgressBar#statusBar::chunk {{
        background: {grad};
        border-radius: 10px;
    }}
    """


def progress_style_success() -> str:
    t = TOKENS
    return f"""
    QProgressBar#statusBar {{
        background: {t.success_bg};
        border: 1px solid {t.success_border};
        border-radius: 12px;
        color: {t.success_text};
        padding: 2px;
        min-height: 24px;
        text-align: center;
        font-weight: 700;
    }}
    QProgressBar#statusBar::chunk {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4ADE80, stop:1 #22C55E);
        border-radius: 10px;
    }}
    """


def progress_style_error() -> str:
    t = TOKENS
    return f"""
    QProgressBar#statusBar {{
        background: {t.error_bg};
        border: 1px solid {t.error_border};
        border-radius: 12px;
        color: {t.error_text};
        padding: 2px;
        min-height: 24px;
        text-align: center;
        font-weight: 700;
    }}
    QProgressBar#statusBar::chunk {{
        background: #FB7185;
        border-radius: 10px;
    }}
    """


def build_dialog_stylesheet() -> str:
    t = TOKENS
    return f"""
    QDialog {{
        background: {t.background};
        color: {t.foreground};
        font-family: {t.font_ui};
    }}
    QLabel {{
        background: {t.muted};
        border: 1px solid {t.border};
        border-radius: 12px;
        padding: 12px;
    }}
    """
