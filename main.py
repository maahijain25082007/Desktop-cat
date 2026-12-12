
import sys
import random
from pathlib import Path

from PySide6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap, QTransform


class CatWindow(QWidget):

    def __init__(self):
        super().__init__()

        # Window settings
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(200, 200, 220, 260)

        # Cat display
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.cat = QLabel()
        self.cat.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.cat)

        # Load walking frames
        self.walking_frames = self.load_frames(
            "walking", "frame"
        )

        # Load sitting idle frames
        self.idle_frames = self.load_frames(
            "sitting_idle", "frame"
        )

        # Load sleeping frames
        self.sleeping_frames = self.load_frames(
            "sitting_sleep", "sleep"
        )

        # Cat settings
        self.state = "walking"
        self.direction = 1
        self.speed = 4
        self.current_frame = 0

        # Mouse settings
        self.drag_position = None
        self.press_position = None
        self.dragged = False

        # Screen boundaries
        self.screen = QApplication.primaryScreen().availableGeometry()

        # Animation timer
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.update_frame)

        # Movement timer
        self.movement_timer = QTimer(self)
        self.movement_timer.timeout.connect(self.update_position)
        self.movement_timer.start(30)

        # Behaviour timer
        self.behaviour_timer = QTimer(self)
        self.behaviour_timer.setSingleShot(True)
        self.behaviour_timer.timeout.connect(self.change_behaviour)

        # Start the cat
        self.start_walking()

    # Load animation frames
    def load_frames(self, folder_name, file_prefix):

        folder = Path(__file__).parent / "assets" / folder_name
        frames = []

        for i in range(1, 9):

            image_path = folder / f"{file_prefix}_{i:02d}.png"
            pixmap = QPixmap(str(image_path))

            if pixmap.isNull():
                raise FileNotFoundError(
                    f"Could not load image: {image_path}"
                )

            frames.append(pixmap)

        return frames

    # Start the correct animation speed
    def start_animation(self):

        if self.state == "walking":
            self.animation_timer.start(120)

        elif self.state == "idle":
            self.animation_timer.start(500)

        elif self.state == "sleeping":
            self.animation_timer.start(700)

    # Display animation frames
    def update_frame(self):

        if self.state == "walking":
            frames = self.walking_frames

        elif self.state == "idle":
            frames = self.idle_frames

        else:
            frames = self.sleeping_frames

        pixmap = frames[self.current_frame]

        # Flip walking cat according to direction
        if self.state == "walking" and self.direction == -1:

            pixmap = pixmap.transformed(
                QTransform().scale(-1, 1)
            )

        scaled_pixmap = pixmap.scaled(
            180,
            240,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.cat.setPixmap(scaled_pixmap)

        self.current_frame = (
            self.current_frame + 1
        ) % len(frames)

    # Move the cat across the desktop
    def update_position(self):

        if self.drag_position is not None:
            return

        if self.state != "walking":
            return

        new_x = self.x() + (
            self.speed * self.direction
        )

        left_edge = self.screen.left()
        right_edge = self.screen.right() - self.width() + 1

        # Turn around at screen edges
        if new_x <= left_edge:

            new_x = left_edge
            self.direction = 1

        elif new_x >= right_edge:

            new_x = right_edge
            self.direction = -1

        self.move(new_x, self.y())

    # Start walking
    def start_walking(self):

        self.behaviour_timer.stop()

        self.state = "walking"
        self.current_frame = 0

        self.start_animation()

        # Walk for a random duration
        self.behaviour_timer.start(
            random.randint(10000, 18000)
        )

    # Start sitting idle
    def start_idle(self):

        self.behaviour_timer.stop()

        self.state = "idle"
        self.current_frame = 0

        self.start_animation()

        # Sit for a random duration
        self.behaviour_timer.start(
            random.randint(8000, 14000)
        )

    # Change automatic behaviour
    def change_behaviour(self):

        if self.state == "walking":
            self.start_idle()

        elif self.state == "idle":
            self.start_walking()

    # Start sleeping
    def start_sleeping(self):

        self.behaviour_timer.stop()

        self.state = "sleeping"
        self.current_frame = 0

        self.start_animation()

        # Sleeping continues until the cat is clicked
        # with the right mouse button.

    # Wake up the cat
    def wake_up(self):

        self.behaviour_timer.stop()

        self.state = "idle"
        self.current_frame = 0

        self.start_animation()

        # Sit briefly after waking up
        self.behaviour_timer.start(5000)

    # Mouse press
    def mousePressEvent(self, event):

        if event.button() == Qt.LeftButton:

            self.press_position = event.globalPosition().toPoint()

            self.drag_position = (
                self.press_position - self.frameGeometry().topLeft()
            )

            self.dragged = False

        elif event.button() == Qt.RightButton:

            if self.state == "sleeping":
                self.wake_up()

            else:
                self.start_sleeping()

    # Mouse movement / dragging
    def mouseMoveEvent(self, event):

        if self.drag_position is not None:

            current_position = event.globalPosition().toPoint()

            if (
                self.press_position is not None
                and (current_position - self.press_position).manhattanLength() > 5
            ):
                self.dragged = True

            if self.dragged:
                self.move(current_position - self.drag_position)

    # Mouse release
    def mouseReleaseEvent(self, event):

        if event.button() == Qt.LeftButton:

            was_dragged = self.dragged

            self.drag_position = None
            self.press_position = None
            self.dragged = False

            # A click pets the cat; dragging does not.
            if not was_dragged:

                if self.state == "sleeping":
                    self.wake_up()

                else:
                    self.start_idle()


app = QApplication(sys.argv)

window = CatWindow()
window.show()

sys.exit(app.exec())
