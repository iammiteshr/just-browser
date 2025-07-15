# Just Browser

A simple, lightweight browser built with Python and PyQt5, powered by Chromium's web engine.

## Features

- **Chromium-based rendering** - Uses PyQtWebEngine for modern web standards support
- **Basic navigation** - Back, forward, refresh, and address bar
- **Smart URL handling** - Automatically adds protocols and handles search queries
- **Status updates** - Shows loading status and page load results
- **Clean interface** - Minimal, focused design

## Requirements

- Python 3.6 or higher
- PyQt5 and PyQtWebEngine
- macOS, Linux, or Windows

## Quick Start

### Option 1: One-command start (recommended)
```bash
python start.py
```

This will automatically set up the virtual environment, install dependencies, and launch the browser.

### Option 2: Manual setup
```bash
# Set up virtual environment and install dependencies
python setup.py

# Run the browser
python run.py
```

### Option 3: Traditional approach (if you prefer managing venv yourself)
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the browser
python main.py
```

## Dependencies

The browser requires the following Python packages:

- `PyQt5==5.15.9` - GUI framework
- `PyQtWebEngine==5.15.6` - Chromium web engine
- `requests==2.31.0` - HTTP library for potential future features

## Usage

1. **Navigation**: Use the back (←) and forward (→) buttons to navigate through your browsing history
2. **Refresh**: Click the refresh (⟳) button to reload the current page
3. **Address Bar**: 
   - Enter a URL (e.g., `google.com` or `https://example.com`)
   - Enter search terms (e.g., `python tutorial`) - will search on Google
   - Press Enter or click "Go" to navigate
4. **Status Bar**: Shows loading status and page load results at the bottom

## Architecture

```
just-browser/
├── main.py           # Main browser application
├── setup.py          # Virtual environment setup script
├── run.py            # Run browser with venv
├── start.py          # One-command setup and run
├── requirements.txt  # Python dependencies
├── venv/             # Virtual environment (created by setup.py)
└── README.md         # This file
```

### Key Components

- **BrowserWindow**: Main window class that handles the UI and browser functionality
- **QWebEngineView**: Chromium-based web view for rendering web pages
- **Navigation Bar**: Toolbar with back, forward, refresh, address bar, and go button
- **Status Bar**: Shows loading and error messages

## Customization

You can extend the browser by:

1. **Adding bookmarks**: Implement a bookmark system in the toolbar
2. **Tabs support**: Add tab functionality using `QTabWidget`
3. **Download manager**: Handle file downloads
4. **Settings**: Add preferences and configuration options
5. **Extensions**: Create a plugin system for additional features

## Virtual Environment

The project uses a virtual environment to isolate dependencies. After creating and activating the venv (see Quick Start above), you can:

```bash
# Deactivate when done
deactivate

# Reactivate later
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows
```

## Troubleshooting

### Common Issues

1. **PyQt5 installation fails**: 
   - The setup script will try to install PyQt5 automatically
   - On Linux: You may need system packages `python3-pyqt5` and `python3-pyqt5.qtwebengine`
   - Try: `sudo apt-get install python3-pyqt5 python3-pyqt5.qtwebengine` (Ubuntu/Debian)

2. **Virtual environment creation fails**:
   - Ensure you have Python 3.6+ with venv module
   - Try: `python -m ensurepip --upgrade` to ensure pip is available

3. **Browser crashes on startup**:
   - Make sure you're in the activated virtual environment
   - Check that PyQt5 is properly installed: `python -c "import PyQt5.QtWidgets; print('OK')"`

### System-specific Notes

- **macOS**: May require additional permissions for network access
- **Linux**: Might need `libxss1` and other X11 libraries
- **Windows**: Should work out of the box with Python installed

## Contributing

Feel free to contribute by:
- Adding new features
- Fixing bugs
- Improving the UI
- Adding tests
- Updating documentation

## License

MIT License - feel free to use and modify as needed.

## Future Enhancements

- [ ] Multiple tabs support
- [ ] Bookmarks system
- [ ] Download manager
- [ ] History tracking
- [ ] Private browsing mode
- [ ] Developer tools integration
- [ ] Custom search engines
- [ ] Keyboard shortcuts
- [ ] Themes support 