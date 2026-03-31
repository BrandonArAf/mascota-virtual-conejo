import sys
import os
import random
from PyQt5.QtCore import Qt, QTimer, QPoint, QRect
from PyQt5.QtGui import QPixmap, QCursor, QTransform, QIcon
from PyQt5.QtWidgets import QApplication, QLabel, QMenu, QAction, QDesktopWidget, QSystemTrayIcon

class PetManager:
    def __init__(self, app):
        self.app = app
        self.pets = []
        self.is_hidden = False
        
        # Load shared images to save memory
        self.load_images()
        
        self.setup_tray()
        
        # Create first pet
        self.add_pet()
        
    def load_images(self):
        self.idle_frames = []
        self.idle_frames_left = []
        self.walk_frames = []
        self.walk_frames_left = []
        
        if getattr(sys, 'frozen', False):
            # El programa se está ejecutando como un .exe compilado
            base_dir = sys._MEIPASS
        else:
            # El programa se ejecuta como .py
            base_dir = os.path.dirname(os.path.abspath(__file__))
            
        idle_path = os.path.join(base_dir, "frames", "movimiento y parpadeo base")
        walk_path = os.path.join(base_dir, "frames", "caminar saltar")
        transform = QTransform().scale(-1, 1)
        
        # Load idle
        for i in range(1, 8):
            path = os.path.join(idle_path, f"frame {i}.png")
            if os.path.exists(path):
                original = QPixmap(path)
                pixmap = original.scaledToWidth(180, Qt.SmoothTransformation)
                self.idle_frames.append(pixmap)
                self.idle_frames_left.append(pixmap.transformed(transform, Qt.SmoothTransformation))
                
        # Load walk
        for i in range(1, 8):
            path = os.path.join(walk_path, f"frame {i}.png")
            if os.path.exists(path):
                original = QPixmap(path)
                pixmap = original.scaledToWidth(180, Qt.SmoothTransformation)
                self.walk_frames.append(pixmap)
                self.walk_frames_left.append(pixmap.transformed(transform, Qt.SmoothTransformation))
                
        # Set tray icon to first idle frame
        if self.idle_frames:
            self.tray_icon_img = QIcon(self.idle_frames[0])
        else:
            self.tray_icon_img = QIcon()

    def setup_tray(self):
        self.tray = QSystemTrayIcon(self.tray_icon_img, self.app)
        self.tray.setToolTip("Súper Mascota Virtual 🐰")
        
        menu = QMenu()
        menu.setStyleSheet("QMenu { background-color: white; border: 1px solid gray; font-weight: bold; padding: 5px; }")
        
        add_action = QAction("➕ Añadir un Conejo", menu)
        add_action.triggered.connect(self.add_pet)
        
        self.toggle_action = QAction("👀 Ocultar todos", menu)
        self.toggle_action.triggered.connect(self.toggle_visibility)
        
        quit_action = QAction("👋 Despedir a Todos", menu)
        quit_action.triggered.connect(self.app.quit)
        
        menu.addAction(add_action)
        menu.addAction(self.toggle_action)
        menu.addSeparator()
        menu.addAction(quit_action)
        
        self.tray.setContextMenu(menu)
        self.tray.show()
        
    def add_pet(self, x=None, y=None):
        pet = VirtualPet(self)
        if x is not None and y is not None:
            pet.move(x, y)
        self.pets.append(pet)
        if not self.is_hidden:
            pet.show()
            
    def remove_pet(self, pet):
        if pet in self.pets:
            self.pets.remove(pet)
            pet.close()
            
    def toggle_visibility(self):
        self.is_hidden = not self.is_hidden
        self.toggle_action.setText("👀 Mostrar todos" if self.is_hidden else "👀 Ocultar todos")
        for pet in self.pets:
            if self.is_hidden:
                pet.hide()
            else:
                pet.show()


class VirtualPet(QLabel):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.current_frame = 0
        self.state = 'idle' # 'idle', 'walk'
        self.direction = 'right' # 'right' or 'left'
        self.behavior = 'wander' # 'wander', 'mouse'
        
        self.screen_rect = QDesktopWidget().availableGeometry()
        
        if self.manager.idle_frames:
            self.setPixmap(self.manager.idle_frames[0])
            self.resize(self.manager.idle_frames[0].width(), self.manager.idle_frames[0].height())
            
        # Start random position on width
        start_x = random.randint(0, self.screen_rect.width() - self.width())
        start_y = self.screen_rect.height() - self.height()
        self.move(start_x, start_y)
        
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_animation)
        self.anim_timer.start(250)
        
        self.state_timer = QTimer(self)
        self.state_timer.timeout.connect(self.change_state)
        self.state_timer.start(random.randint(4000, 8000))
        
        self.dragging = False
        self.offset = QPoint()

    def update_animation(self):
        # Frame selection
        frames = []
        if self.state == 'idle':
            frames = self.manager.idle_frames if self.direction == 'right' else self.manager.idle_frames_left
        else: # walk
            frames = self.manager.walk_frames if self.direction == 'right' else self.manager.walk_frames_left
            
        self.current_frame = (self.current_frame + 1) % len(frames)
            
        if frames:
            self.setPixmap(frames[self.current_frame])
            
        if self.dragging:
            return
            
        floor_y = self.screen_rect.height() - self.height()
        step = 4
        new_x = self.x()
        y_pos = self.y()

        # Handle X movement based on behavior
        if self.state == 'walk':
            if self.behavior == 'mouse':
                # Move towards mouse X
                target_x = QCursor.pos().x() - (self.width() // 2)
                if abs(self.x() - target_x) > step:
                    self.direction = 'right' if target_x > self.x() else 'left'
                    new_x += step if self.direction == 'right' else -step
                else:
                    self.state = 'idle' # Reached mouse
                    
            else: # wander
                new_x += step if self.direction == 'right' else -step
                if new_x <= 0:
                    self.direction = 'right'
                    new_x = 0
                elif new_x + self.width() >= self.screen_rect.width():
                    self.direction = 'left'
                    new_x = self.screen_rect.width() - self.width()

        # Gravity logic
        gravity = 8
        if y_pos < floor_y:
            y_pos += gravity
            if y_pos > floor_y:
                y_pos = floor_y
        elif y_pos > floor_y:
            y_pos = floor_y

        self.move(new_x, y_pos)

    def change_state(self):
        # If behavior is mouse, randomly stop for a sec
        if self.behavior == 'mouse' and self.state == 'walk':
            if random.random() > 0.7:
                self.state = 'idle'
                self.anim_timer.setInterval(250)
            self.state_timer.start(random.randint(2000, 4000))
            return

        # Normal wander behavior
        if self.state == 'idle':
            self.state = 'walk'
            self.anim_timer.setInterval(150)
            if random.random() > 0.4:
                self.direction = 'left' if self.direction == 'right' else 'right'
            self.state_timer.start(random.randint(3000, 6000))
        else:
            self.state = 'idle'
            self.anim_timer.setInterval(250)
            self.state_timer.start(random.randint(3000, 7000))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.offset = event.pos()
            self.setCursor(Qt.ClosedHandCursor)
            
        elif event.button() == Qt.RightButton:
            menu = QMenu(self)
            menu.setStyleSheet("QMenu { background-color: white; border: 1px solid gray; font-weight: bold; padding: 5px; }")
            
            # Option Follow Mouse
            mode_action = QAction("📍 Dejar de seguir al ratón", self) if self.behavior == 'mouse' else QAction("🎯 Seguir al ratón", self)
            mode_action.triggered.connect(self.toggle_mouse_follow)
            
            # Option Clone
            clone_action = QAction("👯 Crear Amigo", self)
            clone_action.triggered.connect(lambda: self.manager.add_pet(max(0, self.x() - 100), self.y()))
            
            quit_action = QAction("👋 Despedir", self)
            quit_action.triggered.connect(lambda: self.manager.remove_pet(self))
            
            menu.addAction(mode_action)
            menu.addAction(clone_action)
            menu.addSeparator()
            menu.addAction(quit_action)
            
            menu.exec_(QCursor.pos())

    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.offset)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = False
            self.setCursor(Qt.ArrowCursor)

    def toggle_mouse_follow(self):
        if self.behavior == 'mouse':
            self.behavior = 'wander'
            self.state = 'idle'
        else:
            self.behavior = 'mouse'
            self.state = 'walk'
            

if __name__ == '__main__':
    QApplication.setQuitOnLastWindowClosed(False)
    
    app = QApplication(sys.argv)
    manager = PetManager(app)
    
    sys.exit(app.exec_())
