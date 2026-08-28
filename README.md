# Comet

A modern desktop client/contact management application built with Python and PySide6. Organize clients, filter by company, manage notes, and quickly access contacts with a global hotkey.

![Comet](https://img.shields.io/badge/Python-3.12+-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.6+-green.svg)

## Features

- **Modern SaaS-style UI** — Dark theme (default) with purple accents, rounded cards, clean typography
- **Client CRUD** — Add, edit, and delete clients with full contact details, photos, notes, and status
- **Company filtering** — Company field doubles as a filter tag in the client list
- **Dashboard** — Statistics, top companies, recent clients
- **Global Hotkey** — `Ctrl + Alt + C` to show/hide from anywhere
- **System Tray** — Runs in background; close button hides to tray
- **Quick Search** — Instant search across name, email, phone, company, and more
- **Single Instance** — Only one app window at a time

## Requirements

- Python 3.12 or newer
- Windows 10/11 (primary target; also works on macOS/Linux)

## Installation

```powershell
cd client_manager
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running

```bash
python main.py
```

## Keyboard Shortcuts

| Hotkey | Action |
|--------|--------|
| `Ctrl + Alt + C` | Show/hide Comet |
| `Ctrl + N` | Add new client |
| `Ctrl + E` | Edit selected client |
| `Ctrl + F` | Focus search field |
| `Delete` | Delete selected client |
| `Enter` | Open selected client |
| `Escape` | Clear search / close focus |

## Editing & Deleting Clients

- Select a client, then click **Edit Client** or **Delete Client** in the detail panel
- **Double-click** a client row to edit
- **Right-click** a client row for Edit / Delete menu
- Use **Ctrl+E** to edit the selected client
- Use **Delete** to remove the selected client (with confirmation)

## Application Data Location

| Platform | Location |
|----------|----------|
| **Windows** | `%LOCALAPPDATA%\Comet\` |
| **macOS** | `~/Library/Application Support/Comet/` |
| **Linux** | `~/.local/share/Comet/` |

## Building an Executable

```bash
pip install pyinstaller
pyinstaller --name "Comet" --windowed --onefile --add-data "app;app" main.py
```

## License

Personal use project. Modify and extend as needed.
