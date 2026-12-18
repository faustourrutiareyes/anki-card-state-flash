"""Card State Flash: flash the window border when a card appears,
colored by whether the card is new, learning, relearning or review."""

from __future__ import annotations

from typing import Any

from anki.cards import Card
from anki.consts import (
    CARD_TYPE_LRN,
    CARD_TYPE_NEW,
    CARD_TYPE_RELEARNING,
    CARD_TYPE_REV,
)
from aqt import gui_hooks, mw
from aqt.qt import QColor, QPainter, Qt, QVariantAnimation, QWidget

STATE_BY_CARD_TYPE = {
    CARD_TYPE_NEW: "new",
    CARD_TYPE_LRN: "learning",
    CARD_TYPE_RELEARNING: "relearning",
    CARD_TYPE_REV: "review",
}

DEFAULTS: dict[str, Any] = {
    "new_color": "#3b82f6",
    "learning_color": "#ef4444",
    "relearning_color": "#ef4444",
    "review_color": "#22c55e",
    "border_width": 28,
    "duration_ms": 800,
    "opacity": 0.9,
}

# Share of the animation spent fading in. The rest is the fade out.
FADE_IN = 0.15


def number(config: dict[str, Any], key: str, low: float, high: float) -> float:
    """A numeric setting kept within range, or its default if it isn't a number."""
    try:
        value = float(config.get(key, DEFAULTS[key]))
    except (TypeError, ValueError):
        value = float(DEFAULTS[key])
    return max(low, min(high, value))


def color_for(config: dict[str, Any], state: str) -> QColor:
    """The color set for a card state, or its default if it can't be read."""
    key = f"{state}_color"
    color = QColor(str(config.get(key, "")))
    return color if color.isValid() else QColor(DEFAULTS[key])


class BorderOverlay(QWidget):
    """A see-through layer over the Anki window that ignores mouse and keyboard."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._color = QColor()
        self._width = 0
        self._peak = 0.0
        self._level = 0.0
        self._animation = QVariantAnimation(self)
        self._animation.setStartValue(0.0)
        self._animation.setKeyValueAt(FADE_IN, 1.0)
        self._animation.setEndValue(0.0)
        self._animation.valueChanged.connect(self._on_tick)
        self._animation.finished.connect(self.hide)
        self.hide()

    def flash(self, color: QColor, width: int, peak: float, duration: int) -> None:
        self.clear()
        self._color, self._width, self._peak = color, width, peak
        self._animation.setDuration(duration)
        self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        self._animation.start()

    def clear(self) -> None:
        self._animation.stop()
        self._level = 0.0
        self.hide()

    def _on_tick(self, value: float) -> None:
        self._level = float(value)
        # Follow the window if it is resized in the middle of a flash.
        self.setGeometry(self.parentWidget().rect())
        self.update()

    def paintEvent(self, event: Any) -> None:
        painter = QPainter(self)
        # One-pixel frames, strongest at the edge and fading inwards.
        for inset in range(self._width):
            color = QColor(self._color)
            color.setAlphaF(
                self._level * self._peak * (1 - inset / self._width) ** 1.5
            )
            painter.setPen(color)
            painter.drawRect(self.rect().adjusted(inset, inset, -inset - 1, -inset - 1))
        painter.end()


class CardStateFlash:
    def __init__(self) -> None:
        self.overlay = BorderOverlay(mw)
        self.last_shown: tuple[int, int, int] | None = None
        self.load_config(mw.addonManager.getConfig(__name__))
        mw.addonManager.setConfigUpdatedAction(__name__, self.load_config)
        gui_hooks.reviewer_did_show_question.append(self.on_question)
        gui_hooks.state_did_change.append(self.on_state_change)

    def load_config(self, config: dict[str, Any] | None) -> None:
        self.config = {**DEFAULTS, **(config or {})}

    def on_question(self, card: Card) -> None:
        # Anki draws the question again when the note is edited during review.
        # Only flash when a card is really being presented.
        shown = (card.id, card.reps, card.type)
        if shown == self.last_shown:
            return
        self.last_shown = shown
        state = STATE_BY_CARD_TYPE.get(card.type)
        if state is None:
            return
        self.overlay.flash(
            color_for(self.config, state),
            int(number(self.config, "border_width", 1, 200)),
            number(self.config, "opacity", 0, 1),
            int(number(self.config, "duration_ms", 100, 10000)),
        )

    def on_state_change(self, new_state: str, old_state: str) -> None:
        if new_state != "review":
            self.last_shown = None
            self.overlay.clear()


if mw is not None:
    card_state_flash = CardStateFlash()
