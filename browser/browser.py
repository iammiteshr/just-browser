import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, 
                            QHBoxLayout, QWidget, QPushButton, QLineEdit, 
                            QToolBar, QAction, QStatusBar, QTabWidget)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, Qt, QPoint, QRect, QRectF, QTimer
from PyQt5.QtGui import QIcon, QKeySequence, QPainter, QPainterPath, QRegion, QCursor

class BrowserTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        
        # Create layout for this tab
        layout = QVBoxLayout(self)
        
        # Create web view for this tab
        self.web_view = QWebEngineView()
        
        # Load custom home page
        home_path = os.path.join(os.path.dirname(__file__), "home.html")
        home_url = QUrl.fromLocalFile(os.path.abspath(home_path))
        self.web_view.setUrl(home_url)
        
        layout.addWidget(self.web_view)
        
        # Connect signals
        self.web_view.urlChanged.connect(self.url_changed)
        self.web_view.loadStarted.connect(self.load_started)
        self.web_view.loadFinished.connect(self.load_finished)
        self.web_view.titleChanged.connect(self.title_changed)
        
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
        
        # Apply rounded corners
        self.apply_rounded_corners()
        
        # Create central widget and layout
        central_widget = QWidget()
        central_widget.setMouseTracking(True)
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Create tab bar with window controls and new tab button
        self.create_tab_bar()
        layout.addWidget(self.tab_bar)
        
        # Create address bar (below tab bar)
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
            QTabWidget {
                border: none;
                background-color: #ffffff;
            }
            QTabWidget::pane {
                border: none;
                background-color: #ffffff;
            }
        """)
        
        layout.addWidget(self.tab_widget)
        
                # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Style the main window with rounded corners and shadow
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #dadce0;
            }
        """)
        
        # Create first tab
        self.create_new_tab()
    
    def create_tab_bar(self):
        """Create Chrome-like tab bar with window controls, tabs, and new tab button"""
        self.tab_bar = QWidget()
        self.tab_bar.setFixedHeight(36)
        self.tab_bar.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                border-bottom: 1px solid #dadce0;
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
                background-color: transparent;
                border: none;
                color: #5f6368;
                font-size: 16px;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #e8eaed;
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
    
    def update_rounded_mask(self):
        """Update the rounded mask for the window"""
        # Always apply rounded corners, even when maximized
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), self.corner_radius, self.corner_radius)
        region = QRegion(path.toFillPolygon().toPolygon())
        self.setMask(region)
    
    def resizeEvent(self, event):
        """Override resize event to update rounded corners"""
        super().resizeEvent(event)
        self.update_rounded_mask()
    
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
                background-color: #ffffff;
                border-bottom: 1px solid #dadce0;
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
                background-color: transparent;
                border: none;
                color: #5f6368;
                font-size: 16px;
                font-weight: bold;
                border-radius: 16px;
            }
            QPushButton:hover {
                background-color: #e8eaed;
            }
        """)
        self.back_btn.clicked.connect(self.go_back)
        address_layout.addWidget(self.back_btn)
        
        # Forward button
        self.forward_btn = QPushButton("→")
        self.forward_btn.setFixedSize(32, 32)
        self.forward_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #5f6368;
                font-size: 16px;
                font-weight: bold;
                border-radius: 16px;
            }
            QPushButton:hover {
                background-color: #e8eaed;
            }
        """)
        self.forward_btn.clicked.connect(self.go_forward)
        address_layout.addWidget(self.forward_btn)
        
        # Refresh button
        self.refresh_btn = QPushButton("⟳")
        self.refresh_btn.setFixedSize(32, 32)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #5f6368;
                font-size: 16px;
                font-weight: bold;
                border-radius: 16px;
            }
            QPushButton:hover {
                background-color: #e8eaed;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_page)
        address_layout.addWidget(self.refresh_btn)
        
        # Add separator after navigation buttons
        separator = QWidget()
        separator.setFixedWidth(8)
        address_layout.addWidget(separator)
        
        # Address bar
        self.address_bar = QLineEdit()
        self.address_bar.setPlaceholderText("Search or enter URL...")
        self.address_bar.returnPressed.connect(self.navigate_to_url)
        self.address_bar.setStyleSheet("""
            QLineEdit {
                background-color: #ffffff;
                border: 1px solid #dadce0;
                border-radius: 24px;
                padding: 8px 16px;
                color: #202124;
                font-size: 14px;
                min-height: 20px;
            }
            QLineEdit:focus {
                border-color: #1a73e8;
                outline: none;
            }
        """)
        address_layout.addWidget(self.address_bar)
        
        # Go button
        go_button = QPushButton("Go")
        go_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #5f6368;
                padding: 8px 12px;
                margin: 2px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #e8eaed;
            }
        """)
        go_button.clicked.connect(self.navigate_to_url)
        address_layout.addWidget(go_button)
    
    def create_new_tab(self, url=None):
        """Create a new tab"""
        new_tab = BrowserTab(self)
        
        # Handle the case where url might be a boolean from action trigger
        if url is not None and not isinstance(url, bool):
            new_tab.web_view.setUrl(QUrl(url))
        # If url is None or boolean, BrowserTab will load the default home page
        
        # Add tab to tab widget
        index = self.tab_widget.addTab(new_tab, "New Tab")
        self.tab_widget.setCurrentIndex(index)
        
        # Create custom tab button
        self.create_custom_tab_button(new_tab, "New Tab")
        
        return new_tab
    
    def create_custom_tab_button(self, tab_widget, title):
        """Create a custom tab button for the tab bar"""
        # Create container widget for tab button and close button
        tab_container = QWidget()
        tab_container.setFixedHeight(28)
        tab_container.setMinimumWidth(140)
        tab_container.setMaximumWidth(240)
        
        # Create horizontal layout for tab content
        tab_layout = QHBoxLayout(tab_container)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.setSpacing(0)
        
        # Create the main tab button
        tab_button = QPushButton(title)
        tab_button.setFixedHeight(28)
        tab_button.setSizePolicy(tab_button.sizePolicy().Expanding, tab_button.sizePolicy().Fixed)
        tab_button.setStyleSheet("""
            QPushButton {
                background-color: #f8f9fa;
                color: #5f6368;
                border: 1px solid #dadce0;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-right: none;
                padding: 4px 8px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #e8eaed;
            }
        """)
        
        # Create close button
        close_button = QPushButton("×")
        close_button.setFixedSize(20, 26)
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #f8f9fa;
                color: #5f6368;
                border: 1px solid #dadce0;
                border-bottom: none;
                border-top-right-radius: 8px;
                border-left: none;
                padding: 0px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ea4335;
                color: white;
            }
        """)
        
        # Add buttons to layout
        tab_layout.addWidget(tab_button)
        tab_layout.addWidget(close_button)
        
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
                        background-color: #ffffff;
                        color: #202124;
                        border: 1px solid #dadce0;
                        border-bottom: 2px solid #1a73e8;
                        border-top-left-radius: 8px;
                        border-right: none;
                        padding: 4px 8px;
                        text-align: left;
                    }
                """)
                tab_container.close_button.setStyleSheet("""
                    QPushButton {
                        background-color: #ffffff;
                        color: #5f6368;
                        border: 1px solid #dadce0;
                        border-bottom: 2px solid #1a73e8;
                        border-top-right-radius: 8px;
                        border-left: none;
                        padding: 0px;
                        font-size: 14px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #ea4335;
                        color: white;
                    }
                """)
            else:
                # Inactive tab styling
                tab_container.tab_button.setStyleSheet("""
                    QPushButton {
                        background-color: #f8f9fa;
                        color: #5f6368;
                        border: 1px solid #dadce0;
                        border-bottom: none;
                        border-top-left-radius: 8px;
                        border-right: none;
                        padding: 4px 8px;
                        text-align: left;
                    }
                    QPushButton:hover {
                        background-color: #e8eaed;
                    }
                """)
                tab_container.close_button.setStyleSheet("""
                    QPushButton {
                        background-color: #f8f9fa;
                        color: #5f6368;
                        border: 1px solid #dadce0;
                        border-bottom: none;
                        border-top-right-radius: 8px;
                        border-left: none;
                        padding: 0px;
                        font-size: 14px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #ea4335;
                        color: white;
                    }
                """)
    
    def close_tab(self, index):
        """Close a tab"""
        if self.tab_widget.count() > 1:
            self.tab_widget.removeTab(index)
        else:
            # Close the entire window when closing the last tab
            self.close()
    
    def tab_changed(self, index):
        """Handle tab change"""
        current_tab = self.get_current_tab()
        if current_tab:
            # Update address bar with current tab's URL
            current_url = current_tab.web_view.url()
            # Don't show file URLs for home page
            if current_url.isLocalFile() and current_url.fileName() == "home.html":
                self.address_bar.setText("")
                self.address_bar.setPlaceholderText("Search or enter URL...")
            else:
                self.address_bar.setText(current_url.toString())
                self.address_bar.setPlaceholderText("Enter URL or search...")
    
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
        url = self.address_bar.text().strip()
        
        if not url:
            return
            
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            if '.' in url and ' ' not in url:
                url = 'https://' + url
            else:
                # Treat as search query
                url = f'https://www.google.com/search?q={url}'
        
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.setUrl(QUrl(url))
        
    def update_url_bar(self, url):
        """Update the address bar with the current URL"""
        # Only update if this is the current tab
        current_tab = self.get_current_tab()
        if current_tab and current_tab.web_view.url() == url:
            # Don't show file URLs for home page
            if url.isLocalFile() and url.fileName() == "home.html":
                self.address_bar.setText("")
                self.address_bar.setPlaceholderText("Search or enter URL...")
            else:
                self.address_bar.setText(url.toString())
                self.address_bar.setPlaceholderText("Enter URL or search...")
        
    def load_started(self):
        """Called when page load starts"""
        self.status_bar.showMessage("Loading...")
        
    def load_finished(self, success):
        """Called when page load finishes"""
        if success:
            self.status_bar.showMessage("Page loaded successfully", 2000)
        else:
            self.status_bar.showMessage("Failed to load page", 2000)

