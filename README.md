# LiteOS

**A lightweight Python-based virtual operating system that runs in your terminal.**

LiteOS is a small virtual operating system written in Python. It features a terminal shell, virtual filesystem, built-in App Manager, local web hosting, LiteCode interpreter, and Pygame applications.

## Features

- **Terminal Shell** – Linux-inspired commands and terminal interface.
- **Simulated Boot and Shutdown** – Startup and shutdown animations with progress bars.
- **Virtual Filesystem** – Stores LiteOS files inside the `./os` directory.
- **App Manager** – Install, list, and delete built-in applications.
- **Local Web Hosting** – Host your own HTML projects using a local web server.
- **LiteCode** – A simple programming language using `.lite` files.
- **3D Cube Renderer** – Rotating 3D wireframe cube powered by Pygame.
- **Serial Monitor** – Connect to and communicate with serial COM ports.
- **Calculator** – Perform basic mathematical calculations.
- **Mini Games** – Play Guess the Number.
- **Notes** – Save and read text notes.

## Requirements

- Python 3
- Windows, Linux, or macOS
- Internet connection for automatic installation of missing optional dependencies
- Pygame for graphics and the Serial application
- PySerial for serial communication

LiteOS uses Python's standard library for its core functionality. During startup, it checks for and attempts to install missing optional packages.

## Installation

### Windows

1. Download or clone this repository.
2. Open the project folder.
3. Run `run_install.bat` if included in the repository.
4. Choose an installation or startup option from the menu.

You can also start LiteOS manually:

```bash
python lite.py
```

### Manual dependency installation

```bash
python -m pip install pygame pyserial
```

Then run:

```bash
python lite.py
```

## Commands

### Filesystem

| Command | Description |
|---|---|
| `ls` | List directory contents |
| `dir` | List directory contents |
| `pwd` | Show current directory |
| `cd <dir>` | Change directory |
| `mkdir <dir>` | Create a directory |
| `rmdir <dir>` | Remove an empty directory |
| `cat <file>` | Read a file |
| `touch <file>` | Create an empty file |
| `nano <file>` | Write text to a file |
| `write <file>` | Write text to a file |
| `rm <target>` | Remove a file |
| `rm -r <dir>` | Remove a directory recursively |

### System and utilities

| Command | Description |
|---|---|
| `help` | Display available commands |
| `date` | Display system date and time |
| `whoami` | Display current user |
| `uname -a` | Display system information |
| `sysinfo` | Display system information |
| `neofetch` | Display LiteOS system information |
| `echo <text>` | Print text |
| `clear` | Clear the terminal |
| `cls` | Clear the terminal |
| `/cube` | Launch the 3D cube renderer |
| `exit` | Shut down LiteOS |
| `poweroff` | Shut down LiteOS |

### App Manager

| Command | Description |
|---|---|
| `app install <name>` | Install an application |
| `app list` | List installed applications |
| `app delete <name>` | Delete an application |

Available applications:

- `web-hosting`
- `games`
- `calc`
- `notes`
- `litecode`
- `serial`

## Built-in Applications

### Web Hosting

Install:

```bash
app install web-hosting
```

LiteOS creates a project directory:

```text
os/
└── app/
    └── web-hosting/
        ├── files/
        └── 1/
            └── index.html
```

Each numbered project folder must contain an `index.html` file.

Start project 1 on port 8000:

```bash
/host 8000 1
```

Open the website:

```text
http://127.0.0.1:8000
```

The server also listens on network interfaces, allowing other devices on your local network to access the hosted website using your computer's local IP address.

Stop hosted websites:

```bash
/stopweb
```

Stop a specific port:

```bash
/stopweb 8000
```

Keep LiteOS running while hosting a website.

**Note:** The web server listens on all network interfaces. Only host content you intend to make accessible to devices that can reach your computer.

### LiteCode

Install:

```bash
app install litecode
```

LiteCode programs use the `.lite` file extension.

Example:

```text
# My first LiteCode program
print "Hello from LiteOS!"
print "Welcome to LiteCode!"
```

Run a program:

```bash
litecode hello.lite
```

Current LiteCode features:
- `print` statements with single or double quotes.
- Comments beginning with `#` or `//`.
- Blank lines are ignored.

LiteCode is a simple interpreter and currently supports only these statements.

### Serial Monitor

Install:

```bash
app install serial
```

Launch:

```bash
serial
```

Features:
- COM port selection.
- Baud rate configuration.
- Refresh available ports.
- Connect and disconnect.
- Read incoming serial data.
- Send messages to connected devices.
- Automatic incoming-data monitoring.

The Serial application uses Pygame for its interface and PySerial for communication.

### Calculator

Install:

```bash
app install calc
```

Launch:

```bash
calc
```

Or calculate directly:

```bash
calc 2 + 2
```

Supported operations include:

- Addition (`+`)
- Subtraction (`-`)
- Multiplication (`*`)
- Division (`/`)
- Floor division (`//`)
- Modulo (`%`)
- Exponents (`**`)

### Games

Install:

```bash
app install games
```

Launch:

```bash
games
```

Currently includes **Guess the Number**, where you try to guess a randomly selected number between 1 and 20.

Type `back` to return.

### Notes

Install:

```bash
app install notes
```

Save a note:

```bash
notes My first LiteOS note
```

Display saved notes:

```bash
notes
```

Notes are stored in:

```text
os/app/notes/files/notes.txt
```

### 3D Cube Renderer

Run:

```bash
/cube
```

Displays a rotating 3D wireframe cube using Pygame.

Press `ESC`
