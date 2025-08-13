import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, 
                            QHBoxLayout, QWidget, QPushButton, QLineEdit, 
                            QToolBar, QAction, QStatusBar, QTabWidget, QLabel, 
                            QListWidget, QListWidgetItem, QFrame, QShortcut, 
                            QStackedLayout, QGraphicsOpacityEffect, QGraphicsDropShadowEffect)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, Qt, QPoint, QRect, QRectF, QTimer, QPropertyAnimation, QEasingCurve, QSize
from PyQt5.QtGui import QIcon, QKeySequence, QPainter, QPainterPath, QRegion, QCursor

class BrowserTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        
        # Create layout for this tab
        layout = QVBoxLayout(self)
        
        # Create stacked layout to switch between Sphere and WebView
        self.stack = QStackedLayout()
        layout.addLayout(self.stack)
        
        # Create web view for this tab
        self.web_view = QWebEngineView()
        
        # Load custom home page in the background (will show Sphere by default)
        home_path = os.path.join(os.path.dirname(__file__), "home.html")
        home_url = QUrl.fromLocalFile(os.path.abspath(home_path))
        self.web_view.setUrl(home_url)
        
        # Create Sphere view (default for a new tab)
        self.sphere_widget = self.create_sphere_widget()
        
        # Add to stack: Sphere first, then WebView
        self.stack.addWidget(self.sphere_widget)
        self.stack.addWidget(self.web_view)
        self.stack.setCurrentWidget(self.sphere_widget)
        
        # Create overlay for quick new-tab input (shown on Cmd+N)
        self.new_tab_overlay = self.create_new_tab_overlay()
        self.new_tab_overlay.hide()
        
        # Connect signals
        self.web_view.urlChanged.connect(self.url_changed)
        self.web_view.loadStarted.connect(self.load_started)
        self.web_view.loadFinished.connect(self.load_finished)
        self.web_view.titleChanged.connect(self.title_changed)

    def create_sphere_widget(self):
        """Build the Influence Sphere UI for this tab"""
        container = QWidget()
        container.setStyleSheet("""
            QWidget { background: #0e0e0e; }
        """)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("Influence Sphere")
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #e5e5e5;")
        subtitle = QLabel("Context hubs based on your current work")
        subtitle.setStyleSheet("color: #a3a3a3; font-size: 13px;")

        # Simple list of current tabs as a placeholder for LLM-derived clusters
        tabs_list = QListWidget()
        tabs_list.setObjectName("sphereTabsList")
        tabs_list.setStyleSheet("""
            QListWidget { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 12px; color: #e5e5e5; }
            QListWidget::item { padding: 10px; }
            QListWidget::item:selected { background: #2a2a2a; }
        """)
        self.sphere_tabs_list = tabs_list
        tabs_list.itemDoubleClicked.connect(self.on_sphere_item_double_clicked)

        # Placeholder for LLM suggestions
        suggestions_frame = QFrame()
        suggestions_layout = QVBoxLayout(suggestions_frame)
        suggestions_layout.setContentsMargins(12, 12, 12, 12)
        suggestions_layout.setSpacing(6)
        suggestions_frame.setStyleSheet("""
            QFrame { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 12px; }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 10)
        shadow.setColor(Qt.black)
        suggestions_frame.setGraphicsEffect(shadow)
        suggestions_title = QLabel("Suggested hubs")
        suggestions_title.setStyleSheet("font-weight: 700; color: #e5e5e5;")
        suggestion_a = QLabel("• Coding session: GitHub, StackOverflow, Docs")
        suggestion_b = QLabel("• Research: Wikipedia, Google Scholar")
        suggestion_c = QLabel("• Entertainment: YouTube, Reddit")
        for w in [suggestions_title, suggestion_a, suggestion_b, suggestion_c]:
            w.setStyleSheet("color: #bdbdbd;")
            suggestions_layout.addWidget(w)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(tabs_list)
        layout.addWidget(suggestions_frame)
        layout.addStretch(1)
        # Initial population
        self.refresh_sphere()
        return container

    def refresh_sphere(self):
        """Rebuild the list of current tabs shown in the Sphere"""
        if not hasattr(self, 'sphere_tabs_list'):
            return
        self.sphere_tabs_list.clear()
        if not self.parent_window:
            return
        for idx in range(self.parent_window.tab_widget.count()):
            tab = self.parent_window.tab_widget.widget(idx)
            if hasattr(tab, 'web_view'):
                title_text = tab.web_view.title() or tab.web_view.url().toString() or "Untitled"
                item = QListWidgetItem(title_text)
                # Store the tab widget itself to avoid index drift
                item.setData(Qt.UserRole, tab)
                self.sphere_tabs_list.addItem(item)

    def on_sphere_item_double_clicked(self, item):
        tab_widget = item.data(Qt.UserRole)
        if tab_widget and self.parent_window:
            self.parent_window.switch_to_tab(tab_widget)

    def create_new_tab_overlay(self):
        """Create an overlay with an input box for quick navigation"""
        overlay = QWidget(self)
        overlay.setAttribute(Qt.WA_StyledBackground, True)
        overlay.setStyleSheet("""
            QWidget { background: transparent; }
        """)
        overlay.setGeometry(self.rect())

        panel = QFrame(overlay)
        panel.setObjectName("card")
        panel.setStyleSheet("""
            QFrame#card { background: #1a1a1a; border: 1px solid #2a2a2a; border-top-left-radius: 16px; border-top-right-radius: 16px; border-bottom-left-radius: 6px; border-bottom-right-radius: 6px; }
            QFrame#inputRow { background: #2a2a2a; border-radius: 14px; border: 1px solid #3a3a3a; }
            QLineEdit { background: transparent; border: none; color: #e5e5e5; font-size: 16px; padding: 8px 0; }
            QPushButton#iconBtn { background: transparent; border: none; color: #cfcfcf; border-radius: 12px; padding: 6px; }
            QPushButton#iconBtn:hover { background: #3a3a3a; color: #ffffff; }
            QLabel#secondary { color: #8a8a8a; }
            QPushButton#chip { background: #1a1a1a; border: 1px solid #2a2a2a; color: #d9d9d9; padding: 6px 10px; border-radius: 12px; }
            QPushButton#chip:hover { background: #232323; }
        """)
        panel.setFixedWidth(820)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 14, 18, 14)
        panel_layout.setSpacing(10)

        input_row = QFrame(panel)
        input_row.setObjectName("inputRow")
        input_row_layout = QHBoxLayout(input_row)
        input_row_layout.setContentsMargins(12, 8, 12, 8)
        input_row_layout.setSpacing(8)

        left_icon = QLabel("🔍", input_row)
        left_icon.setStyleSheet("color: #d9d9d9; font-size: 16px;")
        input_row_layout.addWidget(left_icon)

        input_box = QLineEdit(input_row)
        input_box.setPlaceholderText("Write a draft…")
        input_box.returnPressed.connect(lambda: self.on_new_tab_submit(input_box.text()))
        input_row_layout.addWidget(input_box, 1)

        mic_btn = QPushButton("🎤", input_row)
        mic_btn.setObjectName("iconBtn")
        input_row_layout.addWidget(mic_btn)

        send_btn = QPushButton("↑", input_row)
        send_btn.setObjectName("iconBtn")
        send_btn.clicked.connect(lambda: self.on_new_tab_submit(input_box.text()))
        input_row_layout.addWidget(send_btn)

        panel_layout.addWidget(input_row)

        secondary_row = QHBoxLayout()
        plus = QLabel("+", panel)
        plus.setStyleSheet("color: #8a8a8a; font-weight: 600;")
        secondary_row.addWidget(plus)
        secondary = QLabel("Add tabs or files", panel)
        secondary.setObjectName("secondary")
        secondary_row.addWidget(secondary)
        secondary_row.addStretch(1)
        panel_layout.addLayout(secondary_row)

        chips = QHBoxLayout()
        for txt in ["/ say", "+ New Skill", "…"]:
            chip = QPushButton(txt, panel)
            chip.setObjectName("chip")
            chips.addWidget(chip)
        chips.addStretch(1)
        panel_layout.addLayout(chips)

        shadow = QGraphicsDropShadowEffect(panel)
        shadow.setBlurRadius(36)
        shadow.setOffset(0, 10)
        shadow.setColor(Qt.black)
        panel.setGraphicsEffect(shadow)

        # Center the panel
        def position_panel():
            panel.move((overlay.width() - panel.width()) // 2, (overlay.height() - panel.height()) // 2)
        position_panel()
        def handle_overlay_resize(e):
            position_panel()
            QWidget.resizeEvent(overlay, e)
        overlay.resizeEvent = handle_overlay_resize

        # Close overlay on Esc
        esc_shortcut = QShortcut(QKeySequence("Escape"), overlay)
        esc_shortcut.activated.connect(self.hide_new_tab_overlay)

        # Focus input when shown
        def handle_overlay_show(e):
            input_box.setFocus()
            QWidget.showEvent(overlay, e)
        overlay.showEvent = handle_overlay_show
        # Click outside panel to dismiss
        def overlay_mouse_press(event):
            if not panel.geometry().contains(event.pos()):
                self.hide_new_tab_overlay()
            QWidget.mousePressEvent(overlay, event)
        overlay.mousePressEvent = overlay_mouse_press
        
        return overlay

    def show_new_tab_overlay(self):
        self.new_tab_overlay.setGeometry(self.rect())
        self.new_tab_overlay.raise_()
        # Fade + slight scale-in animation for panel
        # Apply opacity effect
        opacity = QGraphicsOpacityEffect(self.new_tab_overlay)
        self.new_tab_overlay.setGraphicsEffect(opacity)
        fade_in = QPropertyAnimation(opacity, b"opacity", self.new_tab_overlay)
        fade_in.setDuration(180)
        fade_in.setStartValue(0.0)
        fade_in.setEndValue(1.0)
        fade_in.setEasingCurve(QEasingCurve.OutCubic)
        self.new_tab_overlay.show()
        fade_in.start(QPropertyAnimation.DeleteWhenStopped)

    def hide_new_tab_overlay(self):
        self.new_tab_overlay.hide()

    def on_new_tab_submit(self, text):
        url = (text or "").strip()
        if not url:
            self.hide_new_tab_overlay()
            return
        if not url.startswith(('http://', 'https://')):
            if '.' in url and ' ' not in url:
                url = 'https://' + url
            else:
                url = f'https://www.google.com/search?q={url}'
        self.show_webview()
        self.web_view.setUrl(QUrl(url))
        self.hide_new_tab_overlay()

    def show_webview(self):
        if self.stack.currentWidget() is not self.web_view:
            self.stack.setCurrentWidget(self.web_view)

    def is_on_sphere(self):
        return self.stack.currentWidget() is self.sphere_widget

    def resizeEvent(self, event):
        # Keep overlay full-size when the tab resizes
        if hasattr(self, 'new_tab_overlay') and self.new_tab_overlay.isVisible():
            self.new_tab_overlay.setGeometry(self.rect())
        super().resizeEvent(event)
        
    def url_changed(self, url):
        if self.parent_window:
            self.parent_window.update_url_bar(url)
    
    def load_started(self):
        if self.parent_window:
            self.parent_window.load_started()
    
    def load_finished(self, success):
        if self.parent_window:
            self.parent_window.load_finished(success)
    
    def title_changed(self, title):
        if self.parent_window:
            self.parent_window.update_tab_title(self, title)


class BrowserWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Just Browser")
        self.setGeometry(100, 100, 1200, 800)
        
        # Remove default window frame
        self.setWindowFlags(Qt.FramelessWindowHint)
        
        # Variables for window dragging and resizing
        self.drag_position = None
        self.resize_direction = None
        self.resize_margin = 8  # Pixel margin for resize handles
        self.corner_radius = 12  # Radius for rounded corners
        self.resizing = False
        
        # Set window attributes for better appearance
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Enable mouse tracking for resize cursor updates
        self.setMouseTracking(True)
        
        # Set up global mouse tracking for resize detection
        self.setup_global_mouse_tracking()
        
        # Set up timer for cursor updates
        self.cursor_timer = QTimer()
        self.cursor_timer.timeout.connect(self.update_cursor_based_on_position)
        self.cursor_timer.start(50)  # Update every 50ms
        
        # Apply rounded corners to the window frame only
        self.apply_rounded_corners()
        
        # Create central widget and layout (no rounded corners here)
        central_widget = QWidget()
        central_widget.setMouseTracking(True)
        self.setCentralWidget(central_widget)
        central_widget.setStyleSheet("""
            QWidget { background: #0e0e0e; border-radius: 0px; }
        """)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Create tab bar with window controls and new tab button
        self.create_tab_bar()
        layout.addWidget(self.tab_bar)
        
        # Create address/navigation bar (back/forward/refresh)
        self.create_address_bar()
        layout.addWidget(self.address_bar_widget)
        
        # Create tab widget (content area only)
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.setMovable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        self.tab_widget.currentChanged.connect(self.tab_changed)
        
        # Hide the default tab bar since we're using custom one
        self.tab_widget.tabBar().hide()
        
        # Style the tab widget content area only
        self.tab_widget.setStyleSheet("""
            QTabWidget { border: none; background: #0e0e0e; }
            QTabWidget::pane { border: none; background: #0e0e0e; }
        """)
        
        layout.addWidget(self.tab_widget)
        
        # Transparent top-level background; mask will create rounded window corners only
        self.setStyleSheet("""
            QMainWindow { background: transparent; }
        """)
        
        # Create first tab
        self.create_new_tab()

        # Global shortcut: Cmd+N to open the new-tab overlay on the sphere
        self.shortcut_new = QShortcut(QKeySequence.New, self)
        self.shortcut_new.activated.connect(self.open_new_tab_overlay)
        
        # Keep Sphere lists up to date initially
        self.refresh_all_spheres()
    
    def create_tab_bar(self):
        """Create Chrome-like tab bar with window controls, tabs, and new tab button"""
        self.tab_bar = QWidget()
        self.tab_bar.setFixedHeight(36)
        self.tab_bar.setStyleSheet("""
            QWidget {
                background: #1f1f1f;
                border: none;
            }
        """)
        
        tab_layout = QHBoxLayout(self.tab_bar)
        tab_layout.setContentsMargins(8, 0, 8, 0)
        tab_layout.setSpacing(4)
        
        # Window controls (minimize, maximize, close) - Chrome style on left for macOS
        controls_widget = QWidget()
        controls_layout = QHBoxLayout(controls_widget)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(6)
        
        # Close button (red circle)
        self.close_btn = QPushButton("")
        self.close_btn.setFixedSize(12, 12)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff5f57;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #ff3b30;
            }
        """)
        self.close_btn.clicked.connect(self.close)
        controls_layout.addWidget(self.close_btn)
        
        # Minimize button (yellow circle)
        self.minimize_btn = QPushButton("")
        self.minimize_btn.setFixedSize(12, 12)
        self.minimize_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffbd2e;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #ffaa00;
            }
        """)
        self.minimize_btn.clicked.connect(self.showMinimized)
        controls_layout.addWidget(self.minimize_btn)
        
        # Maximize/Restore button (green circle)
        self.maximize_btn = QPushButton("")
        self.maximize_btn.setFixedSize(12, 12)
        self.maximize_btn.setStyleSheet("""
            QPushButton {
                background-color: #28ca42;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #20a038;
            }
        """)
        self.maximize_btn.clicked.connect(self.toggle_maximize)
        controls_layout.addWidget(self.maximize_btn)
        
        tab_layout.addWidget(controls_widget)

        # Restore separate address/navigation bar below if needed
        
        # Add small separator after window controls
        separator1 = QWidget()
        separator1.setFixedWidth(8)
        tab_layout.addWidget(separator1)
        
        # Tab container
        self.tab_container = QWidget()
        self.tab_container_layout = QHBoxLayout(self.tab_container)
        self.tab_container_layout.setContentsMargins(0, 0, 0, 0)
        self.tab_container_layout.setSpacing(2)
        
        # Custom tabs will be added here
        self.custom_tabs = []
        
        tab_layout.addWidget(self.tab_container)
        
        # New tab button at the end
        self.new_tab_btn = QPushButton("+")
        self.new_tab_btn.setFixedSize(28, 28)
        self.new_tab_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                border: 1px solid #2a2a2a;
                color: #e5e5e5;
                font-size: 16px;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover {
                background: #2a2a2a;
            }
        """)
        self.new_tab_btn.clicked.connect(self.create_new_tab)
        tab_layout.addWidget(self.new_tab_btn)
        
        # Add flexible spacer to push everything left but allow dragging
        tab_layout.addStretch(1)
        
        # Make tab bar draggable
        self.tab_bar.mousePressEvent = self.title_bar_mouse_press
        self.tab_bar.mouseMoveEvent = self.title_bar_mouse_move
        self.tab_bar.mouseDoubleClickEvent = self.title_bar_double_click
        
    def toggle_maximize(self):
        """Toggle between maximized and normal window state"""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
        
        # Update rounded corners after maximize/restore
        self.update_rounded_mask()
        # Keep translucent background attribute for masked rounding
        self.setAttribute(Qt.WA_TranslucentBackground)
    
    def title_bar_mouse_press(self, event):
        """Handle mouse press on title bar for dragging"""
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    
    def title_bar_mouse_move(self, event):
        """Handle mouse move on title bar for dragging"""
        if event.buttons() == Qt.LeftButton and self.drag_position:
            self.move(event.globalPos() - self.drag_position)
            event.accept()
    
    def title_bar_double_click(self, event):
        """Handle double click on title bar to maximize/restore"""
        if event.button() == Qt.LeftButton:
            self.toggle_maximize()
    
    def apply_rounded_corners(self):
        """Apply rounded corners to the window"""
        self.update_rounded_mask()
        # Re-apply after first show to ensure geometry is final
        QTimer.singleShot(0, self.update_rounded_mask)
    
    def update_rounded_mask(self):
        """Update the rounded mask for the window"""
        # Apply rounded corners to window only
        if not self.isMaximized():
            path = QPainterPath()
            path.addRoundedRect(QRectF(self.rect()), self.corner_radius, self.corner_radius)
            region = QRegion(path.toFillPolygon().toPolygon())
            self.setMask(region)
        else:
            self.clearMask()
    
    def resizeEvent(self, event):
        """Override resize event to update rounded corners"""
        super().resizeEvent(event)
        self.update_rounded_mask()
        QTimer.singleShot(0, self.update_rounded_mask)
    
    def get_resize_direction(self, pos):
        """Determine resize direction based on mouse position"""
        rect = self.rect()
        margin = self.resize_margin
        corner_margin = margin + 5  # Larger area for corners
        
        # Check corners first with larger detection area
        if pos.x() <= corner_margin and pos.y() <= corner_margin:
            return 'top-left'
        elif pos.x() >= rect.width() - corner_margin and pos.y() <= corner_margin:
            return 'top-right'
        elif pos.x() <= corner_margin and pos.y() >= rect.height() - corner_margin:
            return 'bottom-left'
        elif pos.x() >= rect.width() - corner_margin and pos.y() >= rect.height() - corner_margin:
            return 'bottom-right'
        
        # Check edges
        elif pos.x() <= margin:
            return 'left'
        elif pos.x() >= rect.width() - margin:
            return 'right'
        elif pos.y() <= margin:
            return 'top'
        elif pos.y() >= rect.height() - margin:
            return 'bottom'
        
        return None
    
    def update_cursor(self, direction):
        """Update cursor based on resize direction"""
        if direction == 'top-left' or direction == 'bottom-right':
            self.setCursor(Qt.SizeFDiagCursor)
        elif direction == 'top-right' or direction == 'bottom-left':
            self.setCursor(Qt.SizeBDiagCursor)
        elif direction == 'left' or direction == 'right':
            self.setCursor(Qt.SizeHorCursor)
        elif direction == 'top' or direction == 'bottom':
            self.setCursor(Qt.SizeVerCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
    
    def mousePressEvent(self, event):
        """Handle mouse press for window resizing"""
        if event.button() == Qt.LeftButton and not self.isMaximized():
            direction = self.get_resize_direction(event.pos())
            if direction:
                self.resize_direction = direction
                self.resizing = True
                self.drag_position = event.globalPos()
                self.start_geometry = self.geometry()
                event.accept()
                return
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for window resizing and cursor updates"""
        if not self.isMaximized():
            if self.resizing and self.resize_direction and self.drag_position:
                self.resize_window(event.globalPos())
                event.accept()
                return
            else:
                # Update cursor based on position
                direction = self.get_resize_direction(event.pos())
                self.update_cursor(direction)
        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release to stop resizing"""
        if event.button() == Qt.LeftButton:
            self.resizing = False
            self.resize_direction = None
            self.drag_position = None
            self.setCursor(Qt.ArrowCursor)
        super().mouseReleaseEvent(event)
    
    def leaveEvent(self, event):
        """Reset cursor when mouse leaves window"""
        if not self.resizing:
            self.setCursor(Qt.ArrowCursor)
        super().leaveEvent(event)
    
    def resize_window(self, global_pos):
        """Resize window based on drag direction"""
        if not self.resize_direction or not self.drag_position:
            return
        
        delta = global_pos - self.drag_position
        new_geometry = QRect(self.start_geometry)
        
        # Apply resize based on direction
        if 'left' in self.resize_direction:
            new_geometry.setLeft(self.start_geometry.left() + delta.x())
        if 'right' in self.resize_direction:
            new_geometry.setRight(self.start_geometry.right() + delta.x())
        if 'top' in self.resize_direction:
            new_geometry.setTop(self.start_geometry.top() + delta.y())
        if 'bottom' in self.resize_direction:
            new_geometry.setBottom(self.start_geometry.bottom() + delta.y())
        
        # Enforce minimum size
        min_width, min_height = 400, 300
        if new_geometry.width() < min_width:
            if 'left' in self.resize_direction:
                new_geometry.setLeft(new_geometry.right() - min_width)
            else:
                new_geometry.setRight(new_geometry.left() + min_width)
        
        if new_geometry.height() < min_height:
            if 'top' in self.resize_direction:
                new_geometry.setTop(new_geometry.bottom() - min_height)
            else:
                new_geometry.setBottom(new_geometry.top() + min_height)
        
        self.setGeometry(new_geometry)
    
    def setup_global_mouse_tracking(self):
        """Set up global mouse tracking for resize detection"""
        # Enable mouse tracking on central widget and key components
        central_widget = self.centralWidget()
        if central_widget:
            central_widget.setMouseTracking(True)
            
        # Set mouse tracking on tab widget
        if hasattr(self, 'tab_widget'):
            self.tab_widget.setMouseTracking(True)
    
    def update_cursor_based_on_position(self):
        """Update cursor based on current mouse position"""
        if not self.resizing:
            # Get global mouse position
            global_pos = QCursor.pos()
            # Convert to window coordinates
            window_pos = self.mapFromGlobal(global_pos)
            # Check if mouse is within window bounds
            if self.rect().contains(window_pos):
                # Only show resize cursors when not maximized
                if not self.isMaximized():
                    direction = self.get_resize_direction(window_pos)
                    self.update_cursor(direction)
                else:
                    self.setCursor(Qt.ArrowCursor)
            else:
                self.setCursor(Qt.ArrowCursor)
    
    def eventFilter(self, obj, event):
        """Event filter to catch mouse events for resizing"""
        # Only handle events for the main window
        if obj == self and not self.isMaximized():
            if event.type() == event.MouseMove:
                direction = self.get_resize_direction(event.pos())
                if not self.resizing:
                    self.update_cursor(direction)
            elif event.type() == event.MouseButtonPress:
                if event.button() == Qt.LeftButton:
                    direction = self.get_resize_direction(event.pos())
                    if direction:
                        self.resize_direction = direction
                        self.resizing = True
                        self.drag_position = event.globalPos()
                        self.start_geometry = self.geometry()
                        return True
        return super().eventFilter(obj, event)
        
    def create_address_bar(self):
        """Create the address bar widget below the tab bar"""
        self.address_bar_widget = QWidget()
        self.address_bar_widget.setFixedHeight(48)
        self.address_bar_widget.setStyleSheet("""
            QWidget {
                background: #121212;
                border-bottom: 1px solid #1f1f1f;
            }
        """)
        
        address_layout = QHBoxLayout(self.address_bar_widget)
        address_layout.setContentsMargins(16, 8, 16, 8)
        address_layout.setSpacing(8)
        
        # Navigation buttons (back, forward, refresh)
        # Back button
        self.back_btn = QPushButton("←")
        self.back_btn.setFixedSize(32, 32)
        self.back_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                border: 1px solid #2a2a2a;
                color: #e5e5e5;
                font-size: 16px;
                font-weight: bold;
                border-radius: 16px;
            }
            QPushButton:hover {
                background: #2a2a2a;
            }
        """)
        self.back_btn.clicked.connect(self.go_back)
        address_layout.addWidget(self.back_btn)
        
        # Forward button
        self.forward_btn = QPushButton("→")
        self.forward_btn.setFixedSize(32, 32)
        self.forward_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                border: 1px solid #2a2a2a;
                color: #e5e5e5;
                font-size: 16px;
                font-weight: bold;
                border-radius: 16px;
            }
            QPushButton:hover {
                background: #2a2a2a;
            }
        """)
        self.forward_btn.clicked.connect(self.go_forward)
        address_layout.addWidget(self.forward_btn)
        
        # Refresh button
        self.refresh_btn = QPushButton("⟳")
        self.refresh_btn.setFixedSize(32, 32)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                border: 1px solid #2a2a2a;
                color: #e5e5e5;
                font-size: 16px;
                font-weight: bold;
                border-radius: 16px;
            }
            QPushButton:hover {
                background: #2a2a2a;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_page)
        address_layout.addWidget(self.refresh_btn)
        
        # Add separator after navigation buttons
        separator = QWidget()
        separator.setFixedWidth(8)
        address_layout.addWidget(separator)
        # Keep the controls anchored to the left (no Go button)
        address_layout.addStretch(1)
    
    def create_new_tab(self, url=None):
        """Create a new tab"""
        new_tab = BrowserTab(self)
        
        # Handle the case where url might be a boolean from action trigger
        if url is not None and not isinstance(url, bool):
            new_tab.show_webview()
            new_tab.web_view.setUrl(QUrl(url))
        # If url is None or boolean, BrowserTab will load the default home page
        
        # Add tab to tab widget
        index = self.tab_widget.addTab(new_tab, "New Tab")
        self.tab_widget.setCurrentIndex(index)
        
        # Create custom tab button
        self.create_custom_tab_button(new_tab, "New Tab")
        
        # Keep Sphere lists in all tabs up-to-date
        self.refresh_all_spheres()
        
        return new_tab
    
    def create_custom_tab_button(self, tab_widget, title):
        """Create a custom tab button for the tab bar"""
        # Create container widget for tab button and close button
        tab_container = QWidget()
        tab_container.setFixedHeight(32)
        tab_container.setMinimumWidth(140)
        tab_container.setMaximumWidth(240)
        
        # Create horizontal layout for tab content
        tab_layout = QHBoxLayout(tab_container)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.setSpacing(0)
        tab_layout.setAlignment(Qt.AlignVCenter)
        
        # Create the main tab button
        tab_button = QPushButton(title)
        tab_button.setFixedHeight(32)
        tab_button.setSizePolicy(tab_button.sizePolicy().Expanding, tab_button.sizePolicy().Fixed)
        tab_button.setStyleSheet("""
            QPushButton {
                background: #1f1f1f;               /* inactive idle blends with bar */
                color: #e0e0e0;
                border: 1px solid transparent;     /* reserve border width to prevent width jump */
                border-top-left-radius: 16px;
                border-top-right-radius: 16px;
                border-bottom: none;               /* join to content */
                padding: 0px 30px 0px 14px;        /* room for × */
                text-align: left;
            }
            QPushButton:hover {
                background: #2a2a2a;               /* hover color */
                border-color: #3a3a3a;             /* only change color, not width */
            }
        """)
        
        # Create inline close button and reserve space via padding (no separate area)
        close_button = QPushButton("×", tab_button)
        close_button.setFixedSize(16, 16)
        close_button.setStyleSheet("""
            QPushButton {
                background: transparent;            /* default: just an X */
                color: #f0f0f0;
                border: 1px solid transparent;     /* reserve border width */
                border-radius: 6px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #2a2a2a;               /* hover rounded box */
                color: #ffffff;
                border-color: #3a3a3a;
            }
        """)
        # Position the close button inside the right side of the tab
        def position_close():
            cx = max(4, tab_button.width() - close_button.width() - 8)
            cy = max(0, (tab_button.height() - close_button.height()) // 2)
            close_button.move(cx, cy)
        position_close()
        close_button.raise_()
        def _resize_event(e):
            position_close()
            QPushButton.resizeEvent(tab_button, e)
        tab_button.resizeEvent = _resize_event
        # Hover visibility on tab and close button
        close_button.hide()
        def _enter_event(e):
            close_button.show()
            QPushButton.enterEvent(tab_button, e)
        def _defer_hide():
            if not tab_button.underMouse() and not close_button.underMouse():
                close_button.hide()
        def _leave_event(e):
            QTimer.singleShot(50, _defer_hide)
            QPushButton.leaveEvent(tab_button, e)
        tab_button.enterEvent = _enter_event
        tab_button.leaveEvent = _leave_event
        def _close_enter(e):
            close_button.show()
            QPushButton.enterEvent(close_button, e)
        def _close_leave(e):
            QTimer.singleShot(50, _defer_hide)
            QPushButton.leaveEvent(close_button, e)
        close_button.enterEvent = _close_enter
        close_button.leaveEvent = _close_leave
        
        # Add buttons to layout
        tab_layout.addWidget(tab_button)
        
        # Store references
        tab_container.tab_widget = tab_widget
        tab_container.tab_button = tab_button
        tab_container.close_button = close_button
        
        
        # Connect click events
        tab_button.clicked.connect(lambda: self.switch_to_tab(tab_widget))
        close_button.clicked.connect(lambda: self.close_custom_tab(tab_container))
        
        # Add to custom tabs list and container
        self.custom_tabs.append(tab_container)
        self.tab_container_layout.addWidget(tab_container)
        
        # Set as active tab
        self.set_active_tab(tab_container)
    
    def switch_to_tab(self, tab_widget):
        """Switch to the specified tab"""
        index = self.tab_widget.indexOf(tab_widget)
        if index >= 0:
            self.tab_widget.setCurrentIndex(index)
            
            # Update custom tab button appearance
            for tab_container in self.custom_tabs:
                if tab_container.tab_widget == tab_widget:
                    self.set_active_tab(tab_container)
                    break

    def open_new_tab_overlay(self):
        """Cmd+N: Show overlay on Sphere, or create a new Sphere tab and show it"""
        current_tab = self.get_current_tab()
        target_tab = current_tab
        if not current_tab or not getattr(current_tab, 'is_on_sphere', lambda: False)():
            target_tab = self.create_new_tab()
        if target_tab:
            target_tab.show_new_tab_overlay()

    def refresh_all_spheres(self):
        """Ask each tab to refresh its Sphere list of tabs"""
        for idx in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(idx)
            if hasattr(tab, 'refresh_sphere'):
                tab.refresh_sphere()

    def close_custom_tab(self, tab_container):
        """Close a custom tab"""
        tab_widget = tab_container.tab_widget
        index = self.tab_widget.indexOf(tab_widget)
        
        if self.tab_widget.count() > 1:
            # Remove from custom tabs list
            if tab_container in self.custom_tabs:
                self.custom_tabs.remove(tab_container)
            
            # Remove from layout
            self.tab_container_layout.removeWidget(tab_container)
            tab_container.deleteLater()
            
            # Remove from tab widget
            self.tab_widget.removeTab(index)
            
            # If we closed the active tab, activate the next one
            if index < len(self.custom_tabs):
                next_tab = self.custom_tabs[index]
            elif len(self.custom_tabs) > 0:
                next_tab = self.custom_tabs[-1]
            else:
                return
                
            self.switch_to_tab(next_tab.tab_widget)
            # Update Sphere lists
            self.refresh_all_spheres()
        else:
            # Close the entire window when closing the last tab
            self.close()
    
    def set_active_tab(self, active_container):
        """Set the visual state of the active tab"""
        for tab_container in self.custom_tabs:
            if tab_container == active_container:
                # Active tab styling
                tab_container.tab_button.setStyleSheet("""
                    QPushButton {
                        background: #0d0d0d;           /* active */
                        color: #ffffff;
                        border: 1px solid #242424;
                        border-top-left-radius: 18px;
                        border-top-right-radius: 18px;
                        border-bottom: none;
                        padding: 0px 30px 0px 16px;    /* room for × */
                        text-align: left;
                    }
                    QPushButton:hover { background: #161616; }
                """)
                # Hide close until hover even when active (to avoid width jump)
                if hasattr(tab_container, 'close_button') and tab_container.close_button:
                    tab_container.close_button.hide()
            else:
                # Inactive tab styling
                tab_container.tab_button.setStyleSheet("""
                    QPushButton {
                        background: #1f1f1f;           /* inactive idle */
                        color: #e0e0e0;
                        border: 1px solid transparent; /* reserve border width */
                        border-bottom: none;
                        border-top-left-radius: 16px;
                        border-top-right-radius: 16px;
                        border-right: none;
                        padding: 0px 14px;
                        text-align: left;
                    }
                    QPushButton:hover {
                        background: #2a2a2a;           /* hover inactive */
                        border-color: #3a3a3a;         /* only change color */
                    }
                """)
                # Inline close button styling is handled within the tab button; no separate widget styling needed here
    
    def close_tab(self, index):
        """Close a tab"""
        if self.tab_widget.count() > 1:
            self.tab_widget.removeTab(index)
        else:
            # Close the entire window when closing the last tab
            self.close()
    
    def tab_changed(self, index):
        """Handle tab change"""
        # No address bar to sync
        # Refresh Sphere views when switching
        self.refresh_all_spheres()
    
    def get_current_tab(self):
        """Get the currently active tab"""
        current_index = self.tab_widget.currentIndex()
        if current_index >= 0:
            return self.tab_widget.widget(current_index)
        return None
    
    def update_tab_title(self, tab, title):
        """Update tab title"""
        index = self.tab_widget.indexOf(tab)
        if index >= 0:
            # Limit title length
            short_title = title[:20] + "..." if len(title) > 20 else title
            self.tab_widget.setTabText(index, short_title or "Untitled")
            
            # Update custom tab button text
            for tab_container in self.custom_tabs:
                if tab_container.tab_widget == tab:
                    tab_container.tab_button.setText(short_title or "Untitled")
                    break
        # Keep Sphere lists in sync with titles
        self.refresh_all_spheres()
    
    def go_back(self):
        """Go back in current tab"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.back()
    
    def go_forward(self):
        """Go forward in current tab"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.forward()
    
    def refresh_page(self):
        """Refresh current tab"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.reload()
        
    def navigate_to_url(self):
        """Navigate to the URL entered in the address bar"""
        pass
        
    def update_url_bar(self, url):
        """Update the address bar with the current URL"""
        pass
        
    def load_started(self):
        """Called when page load starts"""
        pass
        
    def load_finished(self, success):
        """Called when page load finishes"""
        pass

