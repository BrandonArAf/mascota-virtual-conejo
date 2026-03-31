import sys
import os
import random
from PyQt5.QtCore import Qt, QTimer, QPoint, QRect
from PyQt5.QtGui import QPixmap, QCursor, QTransform
from PyQt5.QtWidgets import QApplication, QLabel, QMenu, QAction, QDesktopWidget

class VirtualPet(QLabel):
    def __init__(self):
        super().__init__()
        
        # --- Base Window Settings ---
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.idle_frames = []
        self.idle_frames_left = []
        self.walk_frames = []
        self.walk_frames_left = []
        
        self.current_frame = 0
        self.state = 'idle' # 'idle' or 'walk'
        self.direction = 'right' # 'right' or 'left'
        
        # We will set a scale factor just in case images are huge
        # We can try original size first. Based on the images, they might be small pixel art.
        
        # Load all sprites
        self.load_images()
        
        # Set initial image to avoid empty window
        if len(self.idle_frames) > 0:
            self.setPixmap(self.idle_frames[0])
            self.resize(self.idle_frames[0].width(), self.idle_frames[0].height())
        
        # Screen dimensions (excludes taskbar!)
        self.screen_rect = QDesktopWidget().availableGeometry()
        
        # Start exactly at the bottom center of the usable screen
        start_x = self.screen_rect.width() // 2 - self.width() // 2
        start_y = self.screen_rect.height() - self.height()
        self.move(start_x, start_y)
        
        # --- Animation Timer ---
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_animation)
        self.anim_timer.start(250) # 250ms per frame for idle
        
        # --- State Machine Timer ---
        self.state_timer = QTimer(self)
        self.state_timer.timeout.connect(self.change_state)
        self.state_timer.start(random.randint(4000, 8000))
        
        # Drag properties
        self.dragging = False
        self.offset = QPoint()

    def load_images(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        idle_path = os.path.join(base_dir, "frames", "movimiento y parpadeo base")
        walk_path = os.path.join(base_dir, "frames", "caminar saltar")
        
        transform = QTransform().scale(-1, 1) # To flip images left horizontally
        
        # Load 7 frames for idle
        for i in range(1, 8):
            file_name = f"frame {i}.png"
            path = os.path.join(idle_path, file_name)
            if os.path.exists(path):
                original = QPixmap(path)
                # Scale it down so it's not giant
                pixmap = original.scaledToWidth(180, Qt.SmoothTransformation)
                self.idle_frames.append(pixmap)
                self.idle_frames_left.append(pixmap.transformed(transform, Qt.SmoothTransformation))
                
        # Load 7 frames for walk
        for i in range(1, 8):
            file_name = f"frame {i}.png"
            path = os.path.join(walk_path, file_name)
            if os.path.exists(path):
                original = QPixmap(path)
                pixmap = original.scaledToWidth(180, Qt.SmoothTransformation)
                self.walk_frames.append(pixmap)
                self.walk_frames_left.append(pixmap.transformed(transform, Qt.SmoothTransformation))

    def update_animation(self):
        # Frame increment
        self.current_frame = (self.current_frame + 1) % 7
        
        # Choose active list
        if self.state == 'idle':
            frames = self.idle_frames if self.direction == 'right' else self.idle_frames_left
        else:
            frames = self.walk_frames if self.direction == 'right' else self.walk_frames_left
            
        if not frames:
            return # Safety check
            
        self.setPixmap(frames[self.current_frame])
        
        # Movement logic
        floor_y = self.screen_rect.height() - self.height()
        
        if self.state == 'walk' and not self.dragging:
            # Move horizontally
            step = 3
            new_x = self.x() + step if self.direction == 'right' else self.x() - step
            
            # Bounce at screen edges
            if new_x <= 0:
                self.direction = 'right'
                new_x = 0
            elif new_x + self.width() >= self.screen_rect.width():
                self.direction = 'left'
                new_x = self.screen_rect.width() - self.width()
                
            y_pos = self.y()
            # Gravity
            if y_pos < floor_y:
                y_pos += 8 # fall speed
                if y_pos > floor_y:
                    y_pos = floor_y
            elif y_pos > floor_y:
                y_pos = floor_y
                
            self.move(new_x, y_pos)
            
        elif self.state == 'idle' and not self.dragging:
            # Gravity only
            y_pos = self.y()
            if y_pos < floor_y:
                y_pos += 8
                if y_pos > floor_y:
                    y_pos = floor_y
                self.move(self.x(), y_pos)

    def change_state(self):
        if self.state == 'idle':
            self.state = 'walk'
            self.anim_timer.setInterval(150) # walk speed (slower animation)
            if random.random() > 0.4:
                self.direction = 'left' if self.direction == 'right' else 'right'
            self.state_timer.start(random.randint(2500, 6000))
        else:
            self.state = 'idle'
            self.anim_timer.setInterval(250) # idle speed (even slower)
            self.state_timer.start(random.randint(3000, 7000))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            # Store offset from top-left of the pet image
            self.offset = event.pos()
            # Set closed hand cursor
            self.setCursor(Qt.ClosedHandCursor)
        elif event.button() == Qt.RightButton:
            # Context menu for exit option
            menu = QMenu(self)
            
            # Sub-menu action to quit
            quit_action = QAction("👋 Dormir Conejito (Cerrar)", self)
            quit_action.triggered.connect(QApplication.instance().quit)
            
            menu.addAction(quit_action)
            # Style menu
            menu.setStyleSheet("QMenu { background-color: white; border: 1px solid gray; border-radius: 5px; padding: 5px; font-weight: bold; }")
            menu.exec_(QCursor.pos())

    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() == Qt.LeftButton:
            # Move window based on global cursor position and offset
            new_pos = event.globalPos() - self.offset
            self.move(new_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = False
            self.setCursor(Qt.ArrowCursor)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    pet = VirtualPet()
    pet.show()
    
    sys.exit(app.exec_())
