# AIWindows Client

> PyQt6 Desktop-App für Windows 10/11 — AILinux AI-Backend Zugang

![AILinux](https://img.shields.io/badge/AILinux-Backend-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![PyQt6](https://img.shields.io/badge/PyQt6-GUI-green)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-lightblue)

## Features

- **AI Chat** — 659+ Modelle via TriForce Backend
- **PowerShell Terminal** — integriertes Terminal-Panel
- **File Browser** — Datei-Manager mit AI-Analyse
- **MCP Tools** — direkter Zugang zu Backend-Tools
- **Multi-Model** — Modell-Wechsel on-the-fly
- **JWT Auth** — sicherer Login via login.ailinux.me

## Install

```powershell
# Installer herunterladen von:
# https://ailinux.me/downloads/

# Oder aus Source:
pip install -r requirements.txt
python main.py
```

## Updates

The Windows app checks GitHub shortly after startup. **Help → Check for Updates** runs the same check manually. A matching newer stable release offers to open its official release page; the app does not download or run the installer. Pre-releases and portable/CI artifacts are not update candidates. Existing installations are not changed when GitHub is unavailable or no compatible installer is published.

## Backend

Benötigt Zugang zum AILinux/TriForce Backend:

- **Demo (kostenlos):** Registrierung auf [login.ailinux.me](https://login.ailinux.me)
- **Beta-Code:** `AILINUX2026` für erweiterten Zugang
- **Pro:** 17,99€/mo — 630+ Modelle, 250k Tokens/Tag
- **Unlimited:** 59,99€/mo

## Links

- 🌐 Website: [ailinux.me](https://ailinux.me)
- 📦 Downloads: [ailinux.me/downloads](https://ailinux.me/downloads/)
- 🐧 Linux Client: [ailinux-client](https://github.com/derleiti/ailinux-client)
- 💬 Forum: [forum.ailinux.me](https://forum.ailinux.me)

## Author

Markus Leitermann — [@derleiti](https://github.com/derleiti) — Warzenried, Oberpfalz

## License

**This project is licensed under the GNU General Public License v3.0 (GPL-3.0).**

You are free to use, modify, and redistribute this software. If you distribute
modified versions, you must release your changes under the same GPL-3.0 license.

Copyright (c) 2026 Markus Leitermann / AILinuX <support@ailinux.me>
See [LICENSE](./LICENSE) for the full text.
