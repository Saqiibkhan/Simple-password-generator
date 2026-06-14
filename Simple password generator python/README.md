# 🔐 SecurePass — Cryptographically Secure Password Generator

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-FFD43B?logo=python&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-green)
![Security](https://img.shields.io/badge/Security-secrets%20module-critical)
![Tests](https://img.shields.io/badge/Tests-pytest-blue)

**A modern, dark-themed password generator with real-time strength analysis, copy-to-clipboard, and password history — built entirely with Python's standard library + one dependency.**

</div>

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔒 **Cryptographic Security** | Uses Python's `secrets` module (CSPRNG) — never `random` |
| 🎚️ **Flexible Length** | Slide from 4 to 128 characters with quick presets (8 / 12 / 16 / 24 / 32) |
| ☑️ **Character Sets** | Toggle uppercase, lowercase, digits, symbols independently |
| 🚫 **Ambiguity Filter** | Optionally exclude visually similar chars (0, O, l, 1, I) |
| 📊 **Strength Meter** | Real-time Shannon entropy calculation with animated bar |
| 📋 **Clipboard** | One-click copy; mini-copy buttons in history too |
| 🕓 **History** | Last 5 passwords stored for easy reference or restoration |
| 👁️ **Show/Hide** | Toggle password visibility with eye icon |
| ⌨️ **Hotkeys** | `Enter` / `Ctrl+G` = Generate, `Ctrl+C` = Copy |
| 🌙 **Dark UI** | Neon-cyan / purple accent dark theme — GitHub-showcase ready |

---

## 📁 Folder Structure

```
Simple password generator python/
│
├── password_generator/             # Main package
│   ├── main.py                     # ← Entry point  (run this)
│   │
│   ├── core/                       # Business logic
│   │   ├── __init__.py
│   │   └── generator.py            # Password gen + entropy analysis
│   │
│   ├── ui/                         # GUI layer
│   │   ├── __init__.py
│   │   ├── theme.py                # Design tokens (colours, fonts)
│   │   ├── widgets.py              # Custom widgets (button, meter, tooltip)
│   │   └── app.py                  # Main application window
│   │
│   └── tests/                      # Unit tests
│       └── test_generator.py
│
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### 1 · Prerequisites

- Python **3.10** or newer
- `tkinter` (bundled with the official Python installer on Windows/macOS)
  - Linux: `sudo apt-get install python3-tk`

### 2 · Clone the Repository

```bash
git clone https://github.com/<your-username>/securepass.git
cd securepass
```

### 3 · Install Dependencies

```bash
pip install -r requirements.txt
```

> Only **one** third-party package is required: `pyperclip` for clipboard access.

### 4 · Run the Application

```bash
cd password_generator
python main.py
```

---

## 🖥️ Screenshots

> Dark-mode UI with neon-cyan accents, animated strength meter, and password history panel.

---

## 🧮 How Strength is Calculated

Strength is based on **Shannon entropy**:

```
H = L × log₂(N)
```

| H (bits) | Label | Progress |
|---|---|---|
| < 40 | 🔴 Weak | 0 – 29 % |
| 40 – 59 | 🟡 Fair | 30 – 49 % |
| 60 – 79 | 🟢 Strong | 50 – 74 % |
| ≥ 80 | 💚 Very Strong | 75 – 100 % |

Where **L** = password length and **N** = pool size (number of unique characters available).

---

## 🔑 Why `secrets` and Not `random`?

Python's built-in `random` module uses a *Mersenne Twister* PRNG — it is **not** suitable for security-sensitive operations because its output can theoretically be predicted. The `secrets` module (PEP 506) wraps the OS CSPRNG (`/dev/urandom` on Linux, `CryptGenRandom` on Windows), which is:

- Seeded from hardware entropy.
- Not predictable even if the attacker sees prior outputs.
- The right choice for passwords, tokens, and API keys.

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Enter` | Generate new password |
| `Ctrl + G` | Generate new password |
| `Ctrl + C` | Copy password to clipboard |

---

## 🧪 Running Tests

```bash
cd password_generator
pytest tests/ -v
```

Expected output:

```
tests/test_generator.py::TestBuildPool::test_all_categories_included  PASSED
tests/test_generator.py::TestBuildPool::test_only_digits               PASSED
tests/test_generator.py::TestBuildPool::test_no_category_raises        PASSED
...
15 passed in 0.xx s
```

---

## 📦 Dependencies

| Package | Version | Purpose |
|---|---|---|
| `pyperclip` | ≥ 1.8.2 | Cross-platform clipboard access |
| `pytest` | ≥ 8.0.0 | Unit testing (dev dependency) |
| `tkinter` | stdlib | GUI framework |
| `secrets` | stdlib | CSPRNG password generation |

---

## 🛡️ Security Notes

- **No data is stored** — passwords exist only in memory and the system clipboard.
- **No network requests** — the application is fully offline.
- The clipboard is **not automatically cleared** after copying; consider clearing it manually after use in high-security environments.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

<div align="center">

Made with ❤️ and Python · **Star ⭐ if you find this useful!**

</div>
