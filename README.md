# LiteOS

A lightweight, terminal-based virtual operating system written in Python. LiteOS features a simulated boot and shutdown sequence, a sandboxed virtual filesystem, a built-in app manager, local web hosting, and a 3D wireframe renderer.

---

## Features

* **Simulated Boot & Shutdown:** Animated startup sequence with progress bars, dependency checks, and system diagnostics.
* **Sandboxed Filesystem:** Maps `/` and `~` to a local `./os` directory so file operations stay safely contained.
* **Built-in App Manager:** Install, list, and remove modular apps (`web-hosting`, `games`, `calc`, `notes`) on demand.
* **Local Web Server:** Host static HTML projects directly from LiteOS on any port across your local network.
* **3D Graphics Engine:** Includes a rotating 3D wireframe cube renderer powered by Pygame (`/cube`).
* **Neofetch & System Info:** Inspect runtime metrics, uptime, and storage stats right from the shell.

---

## Quick Start

### Prerequisites
* **Python 3.8+** (uses standard libraries for core functionality)
* **Pygame** *(optional — automatically installed on first boot for the `/cube` 3D renderer)*

### Installation & Running
1. Clone the repository from GitHub:
   ```bash
   git clone https://github.com/AdamProjects26/LiteOS
   cd LiteOS
   ```
2. Run LiteOS:
   ```bash
   python main.py
   ```
   *(Replace `main.py` with your script's filename if different.)*
---

## Commands

### Filesystem & Navigation

| Command | Description |
| :--- | :--- |
| `ls` / `dir` | List files and folders in the current directory |
| `cd <dir>` | Change directory (supports `~` and `/`) |
| `pwd` | Print the current working directory |
| `mkdir <dir>` | Create a new directory |
| `rmdir <dir>` | Remove an empty directory |
| `touch <file>` | Create an empty file |
| `nano <file>` | Write text into a file |
| `cat <file>` | Read and display file contents |
| `rm [-r] <target>` | Delete a file (or a folder with `-r`) |

### System & Utilities

| Command | Description |
| :--- | :--- |
| `help` | Show all available commands |
| `neofetch` | Display ASCII logo and system stats |
| `uname` / `sysinfo` | Show kernel and Python runtime details |
| `whoami` | Print current user (`admin`) |
| `date` | Display current date and time |
| `echo <text>` | Print text to the terminal |
| `/cube` | Launch the 3D wireframe cube window (press `ESC` to exit) |
| `clear` / `cls` | Clear the terminal screen |
| `exit` / `poweroff` | Stop background servers and shut down LiteOS |

---

## Apps

Manage apps using the `app` command:
```bash
app install <name>   # Install an app (web-hosting, games, calc, notes)
app list             # View installed apps
app delete <name>    # Uninstall an app
```

### Available Apps
* **`web-hosting`** — Creates `os/app/web-hosting/1/index.html`.
  * Start a server: `/host <port> <project_number>` (e.g., `/host 8000 1`)
  * Stop a server: `/stopweb [port]`
* **`calc`** — Safe arithmetic expression evaluator (`calc` for interactive mode, or `calc 2 + 2`).
* **`games`** — Play terminal mini-games like *Guess the Number* (`games`).
* **`notes`** — Append and read quick notes saved to `./os/app/notes/files/notes.txt` (`notes <text>`).

---

## Project Structure

```text
LiteOS/
├── main.py          # Core LiteOS kernel, shell, and built-in apps
├── version.txt      # Current version tracker (1.2.0)
└── os/              # Auto-generated virtual filesystem root
    ├── readme.txt
    └── app/         # Installed app data & hosted websites
```

---

## License

This project is open-source and available under the MIT License.
