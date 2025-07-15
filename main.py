#!/usr/bin/env python3
"""
Just Browser - A simple Chromium-based browser built with Python and PyQt5
"""

import sys
from PyQt5.QtWidgets import QApplication
from browser.browser import BrowserWindow

def main():
    """Main function to run the browser application"""
    app = QApplication(sys.argv)
    app.setApplicationName("Just Browser")
    
    # Create and show the browser window
    browser = BrowserWindow()
    browser.show()
    
    # Run the application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main() 