"""Draw the app icon (a light bulb) to src/adaptalux_control/gui/icon.png.

Run from the repo root after `uv sync --extra gui`:  uv run python scripts/draw-icon.py
The PNG is checked in; rerun this only to change the design.
"""

import sys
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QGuiApplication,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

SIZE = 1024
OUT = Path(__file__).resolve().parent.parent / "src/adaptalux_control/gui/icon.png"


def draw(p: QPainter) -> None:
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    # macOS-style rounded square with margin, dark blue background.
    tile = QRectF(100, 100, 824, 824)
    bg = QLinearGradient(tile.topLeft(), tile.bottomLeft())
    bg.setColorAt(0, QColor("#2b3a55"))
    bg.setColorAt(1, QColor("#10172a"))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(bg)
    p.drawRoundedRect(tile, 185, 185)

    # Glow behind the bulb.
    cx, cy = 512.0, 430.0
    glow = QRadialGradient(QPointF(cx, cy), 330)
    glow.setColorAt(0, QColor(255, 220, 120, 150))
    glow.setColorAt(1, QColor(255, 220, 120, 0))
    p.save()
    clip = QPainterPath()
    clip.addRoundedRect(tile, 185, 185)
    p.setClipPath(clip)
    p.setBrush(glow)
    p.drawEllipse(QPointF(cx, cy), 330, 330)
    p.restore()

    # Glass: a circle that narrows into a neck.
    r = 205.0
    neck_top, neck_bottom = cy + 150, 690.0
    neck_half = 92.0
    glass = QPainterPath()
    glass.moveTo(cx - neck_half, neck_bottom)
    glass.cubicTo(cx - neck_half, neck_top + 30, cx - r * 0.95, cy + r * 0.55, cx - r, cy)
    glass.arcTo(QRectF(cx - r, cy - r, 2 * r, 2 * r), 180, -180)
    glass.cubicTo(cx + r * 0.95, cy + r * 0.55, cx + neck_half, neck_top + 30, cx + neck_half, neck_bottom)
    glass.closeSubpath()
    fill = QRadialGradient(QPointF(cx - 60, cy - 70), 300)
    fill.setColorAt(0, QColor("#fffbe6"))
    fill.setColorAt(0.45, QColor("#ffe27a"))
    fill.setColorAt(1, QColor("#f5b52e"))
    p.setBrush(fill)
    p.setPen(QPen(QColor("#e09a1a"), 8))
    p.drawPath(glass)

    # Filament.
    pen = QPen(QColor("#b5650f"), 14, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    fil = QPainterPath()
    fil.moveTo(cx - 45, neck_bottom - 10)
    fil.lineTo(cx - 45, cy + 40)
    for i in range(3):
        x = cx - 45 + i * 30
        fil.quadTo(x + 15, cy - 15, x + 30, cy + 40)
    fil.lineTo(cx + 45, neck_bottom - 10)
    p.drawPath(fil)

    # Highlight on the glass.
    p.setPen(QPen(QColor(255, 255, 255, 170), 22, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawArc(QRectF(cx - r + 45, cy - r + 45, 2 * r - 90, 2 * r - 90), 110 * 16, 50 * 16)

    # Screw base: three grey bands and a dark tip.
    p.setPen(Qt.PenStyle.NoPen)
    top = neck_bottom
    for i in range(3):
        band = QRectF(cx - neck_half - 4, top + i * 38, 2 * (neck_half + 4), 32)
        g = QLinearGradient(band.topLeft(), band.topRight())
        g.setColorAt(0, QColor("#8a93a3"))
        g.setColorAt(0.4, QColor("#e4e8ee"))
        g.setColorAt(1, QColor("#6d7585"))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(band, 14, 14)
    tip = QPainterPath()
    tip.moveTo(cx - 55, top + 112)
    tip.lineTo(cx + 55, top + 112)
    tip.quadTo(cx + 40, top + 160, cx, top + 160)
    tip.quadTo(cx - 40, top + 160, cx - 55, top + 112)
    p.setBrush(QColor("#3a4150"))
    p.drawPath(tip)


def main() -> None:
    app = QGuiApplication(sys.argv)  # noqa: F841 - QPainter needs a Gui application for fonts/pens
    img = QImage(SIZE, SIZE, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    draw(p)
    p.end()
    img.save(str(OUT))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
