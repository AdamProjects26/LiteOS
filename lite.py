import datetime
import ast
import operator
import functools
import http.server
import threading
import itertools
import importlib
import subprocess
import math
import os
import shutil
import sys
import time

try:
  import pygame
except ImportError:
  pygame = None

# Enable ANSI escape codes on Windows CMD
if os.name == "nt":
  os.system("")


CURRENT_VERSION = "1.0"


class Colors:
  RESET = "\033[0m"
  BOLD = "\033[1m"
  GREEN = "\033[92m"
  CYAN = "\033[96m"
  BLUE = "\033[94m"
  YELLOW = "\033[93m"
  RED = "\033[91m"
  GRAY = "\033[90m"


class LiteOS:

  def __init__(self):
    self.os_name = "LiteOS"
    self.version = CURRENT_VERSION
    self.user = "admin"
    self.hostname = "liteos"
    self.storage_folder = os.path.abspath("os")
    self.current_dir = self.storage_folder
    self.running = True
    self.cps = 70  # 70 letters per second
    self.boot_time = time.time()
    self.host_servers = {}

    # Create the real 'os' folder and default files on startup
    self.init_storage()

  def slow_print(self, text=""):
    delay = 1 / self.cps
    in_escape = False
    for char in str(text):
      sys.stdout.write(char)
      sys.stdout.flush()
      # Print ANSI color codes instantly so they don't slow down typing
      if char == "\033":
        in_escape = True
      if not in_escape:
        time.sleep(delay)
      if in_escape and char == "m":
        in_escape = False
    print()

  def progress_bar(self, label="Loading", duration=1.2, width=20):
    steps = width
    step_delay = duration / steps
    for i in range(steps + 1):
      percent = int((i / steps) * 100)
      bar = f"{Colors.GREEN}{'#' * i}{Colors.GRAY}{'.' * (width - i)}{Colors.RESET}"
      sys.stdout.write(f"\r{label} [{bar}] {Colors.CYAN}{percent}%{Colors.RESET}")
      sys.stdout.flush()
      if i < steps:
        time.sleep(step_delay)
    print()

  def init_storage(self):
    if not os.path.exists(self.storage_folder):
      os.makedirs(self.storage_folder)
      welcome_path = os.path.join(self.storage_folder, "readme.txt")
      with open(welcome_path, "w", encoding="utf-8") as f:
        f.write("Welcome to LiteOS! Type 'help' to see available commands.")

  def install_dependencies(self):
    """Install optional third-party packages required by LiteOS."""
    global pygame

    # LiteOS uses Python's standard library for core shell/filesystem.
    # Optional packages power /cube and the Serial app.
    packages = [
        ("pygame", "pygame"),
        ("serial", "pyserial"),
    ]

    for module_name, package_name in packages:
      try:
        importlib.import_module(module_name)
        self.slow_print(
            f"{Colors.GREEN}[  OK  ]{Colors.RESET} "
            f"{package_name} is already installed"
        )
      except ImportError:
        self.slow_print(
            f"{Colors.YELLOW}[ SETUP ]{Colors.RESET} "
            f"Installing missing package: {package_name}"
        )
        try:
          subprocess.run(
              [sys.executable, "-m", "pip", "install", package_name],
              check=True,
          )
          importlib.invalidate_caches()
          importlib.import_module(module_name)
          self.slow_print(
              f"{Colors.GREEN}[  OK  ]{Colors.RESET} "
              f"Installed {package_name}"
          )
        except (subprocess.CalledProcessError, ImportError) as error:
          self.slow_print(
              f"{Colors.RED}[ FAIL ]{Colors.RESET} "
              f"Could not install {package_name}: {error}"
          )
          self.slow_print(
              f"{Colors.YELLOW}You can install it manually with: "
              f"python -m pip install {package_name}{Colors.RESET}"
          )

    # Refresh the optional pygame reference after installation attempts.
    try:
      pygame = importlib.import_module("pygame")
    except ImportError:
      pygame = None

  def install_app(self, app_name):
    """Install a built-in LiteOS app."""
    app_name = app_name.strip().lower()

    if app_name != "web-hosting":
      self.slow_print(
          f"{Colors.RED}app: unknown app '{app_name}'. "
          f"Available app: web-hosting{Colors.RESET}"
      )
      return

    app_root = os.path.join(self.storage_folder, "app", "web-hosting")
    files_dir = os.path.join(app_root, "files")
    project_one = os.path.join(app_root, "1")
    os.makedirs(files_dir, exist_ok=True)
    os.makedirs(project_one, exist_ok=True)

    # App package information is stored separately from hosted projects.
    readme_path = os.path.join(files_dir, "README.txt")
    if not os.path.exists(readme_path):
      with open(readme_path, "w", encoding="utf-8") as file:
        file.write(
            "LiteOS Web Hosting app\\n"
            "Projects are stored in numbered folders: 1, 2, 3, ...\\n"
            "Each project must contain an index.html file.\\n"
            "Start a project with: /host PORT PROJECT_NUMBER\\n"
        )

    manifest_path = os.path.join(files_dir, "manifest.json")
    if not os.path.exists(manifest_path):
      with open(manifest_path, "w", encoding="utf-8") as file:
        file.write(
            '{\\n'
            '  "name": "web-hosting",\\n'
            '  "version": "1.0.0",\\n'
            '  "description": "Simple local web server for LiteOS projects"\\n'
            '}\\n'
        )

    # Create a starter website for project 1 without overwriting user work.
    index_path = os.path.join(project_one, "index.html")
    if not os.path.exists(index_path):
      with open(index_path, "w", encoding="utf-8") as file:
        file.write("""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>My LiteOS Website</title>
  <style>
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      background: #101820;
      color: #ffffff;
      font-family: Arial, sans-serif;
    }
    main { text-align: center; padding: 32px; }
    h1 { color: #00ff88; }
  </style>
</head>
<body>
  <main>
    <h1>My LiteOS Website</h1>
    <p>Web hosting is working!</p>
  </main>
</body>
</html>
""")

    self.slow_print(
        f"{Colors.GREEN}[  OK  ]{Colors.RESET} Installed app: web-hosting"
    )
    self.slow_print(f"App files: {files_dir}")
    self.slow_print(f"Project 1: {project_one}")
    self.slow_print(
        f"Start it with: {Colors.YELLOW}/host 8000 1{Colors.RESET}"
    )

  def installed_apps(self):
    apps_dir = os.path.join(self.storage_folder, "app")
    if not os.path.isdir(apps_dir):
      return []
    return sorted(
        name for name in os.listdir(apps_dir)
        if os.path.isdir(os.path.join(apps_dir, name))
    )

  def list_apps(self):
    apps = self.installed_apps()
    self.slow_print(f"{Colors.CYAN}LiteOS App Manager{Colors.RESET}")
    if not apps:
      self.slow_print("No apps installed. Try: app install games")
      return
    for name in apps:
      self.slow_print(f"  {Colors.GREEN}[ INSTALLED ]{Colors.RESET} {name}")
    self.slow_print(f"{len(apps)} app(s) installed.")

  def install_app(self, app_name):
    """Install a built-in LiteOS app into os/app/<app>/files."""
    app_name = app_name.strip().lower()
    available = ("web-hosting", "games", "calc", "notes", "litecode", "serial")
    if app_name not in available:
      self.slow_print(
          f"{Colors.RED}Unknown app '{app_name}'. Available: "
          f"{', '.join(available)}{Colors.RESET}"
      )
      return

    app_root = os.path.join(self.storage_folder, "app", app_name)
    files_dir = os.path.join(app_root, "files")
    os.makedirs(files_dir, exist_ok=True)

    if app_name == "web-hosting":
      project_one = os.path.join(app_root, "1")
      os.makedirs(project_one, exist_ok=True)
      index_path = os.path.join(project_one, "index.html")
      if not os.path.exists(index_path):
        with open(index_path, "w", encoding="utf-8") as file:
          file.write("""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>My LiteOS Website</title>
  <style>
    body { margin:0; min-height:100vh; display:grid; place-items:center;
      background:#101820; color:white; font-family:Arial,sans-serif; }
    main { text-align:center; padding:32px; }
    h1 { color:#00ff88; }
  </style>
</head>
<body><main><h1>My LiteOS Website</h1>
<p>Web hosting is working!</p></main></body>
</html>
""")
      info = "Projects: numbered folders (1, 2, 3...). Each needs index.html."
    elif app_name == "games":
      info = "LiteOS mini games. Run the 'games' command to play."
    elif app_name == "calc":
      info = "LiteOS calculator. Run 'calc' or 'calc 2 + 2'."
    elif app_name == "litecode":
      sample = os.path.join(files_dir, "hello.lite")
      if not os.path.exists(sample):
        with open(sample, "w", encoding="utf-8") as file:
          file.write('print "Hello from LiteCode!"\n')
      info = (
          "LiteCode programming language. File type: .lite\n"
          "Run files with: litecode <file.lite>"
      )
    elif app_name == "serial":
      info = (
          "Serial app (pygame UI). Run: serial\n"
          "Pick COM port and baud, then read or send."
      )
    else:
      info = "LiteOS notes app. Run 'notes' to create or read notes."

    readme = os.path.join(files_dir, "README.txt")
    with open(readme, "w", encoding="utf-8") as file:
      file.write(f"LiteOS app: {app_name}\n{info}\n")

    self.slow_print(
        f"{Colors.GREEN}[  OK  ]{Colors.RESET} Installed app: {app_name}"
    )
    self.slow_print(f"App directory: {app_root}")

  def delete_app(self, app_name):
    app_name = app_name.strip().lower()
    if not app_name:
      self.slow_print("Usage: app delete <name>")
      return
    app_path = os.path.abspath(
        os.path.join(self.storage_folder, "app", app_name)
    )
    apps_root = os.path.abspath(os.path.join(self.storage_folder, "app"))
    if os.path.commonpath([apps_root, app_path]) != apps_root:
      self.slow_print(f"{Colors.RED}Invalid app name.{Colors.RESET}")
      return
    if not os.path.isdir(app_path):
      self.slow_print(f"{Colors.RED}App '{app_name}' is not installed.{Colors.RESET}")
      return

    if app_name == "web-hosting":
      self.stop_web("")
    shutil.rmtree(app_path)
    self.slow_print(
        f"{Colors.GREEN}[  OK  ]{Colors.RESET} Deleted app: {app_name}"
    )

  def app_installed(self, app_name):
    return os.path.isdir(
        os.path.join(self.storage_folder, "app", app_name)
    )

  def calculator(self, expression=""):
    allowed_ops = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
        ast.Pow: operator.pow, ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def evaluate(node):
      if isinstance(node, ast.Expression):
        return evaluate(node.body)
      if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
      if isinstance(node, ast.BinOp) and type(node.op) in allowed_ops:
        if isinstance(node.op, ast.Pow) and abs(node.right.value) > 100:
          raise ValueError("Exponent is too large")
        return allowed_ops[type(node.op)](evaluate(node.left), evaluate(node.right))
      if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_ops:
        return allowed_ops[type(node.op)](evaluate(node.operand))
      raise ValueError("Only basic arithmetic is supported")

    while True:
      if expression:
        current = expression
        expression = ""
      else:
        current = input(f"{Colors.CYAN}calc>{Colors.RESET} ").strip()
      if current.lower() in ("exit", "quit", "q"):
        break
      if not current:
        continue
      try:
        tree = ast.parse(current, mode="eval")
        result = evaluate(tree)
        self.slow_print(f"= {result}")
      except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as error:
        self.slow_print(f"{Colors.RED}calc: {error}{Colors.RESET}")
      if current and not sys.stdin.isatty():
        break

  def play_games(self):
    import random
    self.slow_print(f"{Colors.CYAN}LiteOS Games{Colors.RESET}")
    self.slow_print("1. Guess the Number")
    self.slow_print("Type 'back' to return.")
    while True:
      choice = input("games> ").strip().lower()
      if choice in ("back", "exit", "quit"):
        return
      if choice in ("1", "guess", "guess the number"):
        secret = random.randint(1, 20)
        self.slow_print("Guess a number between 1 and 20. Type 'back' to cancel.")
        while True:
          guess = input("guess> ").strip().lower()
          if guess == "back":
            break
          try:
            number = int(guess)
            if number == secret:
              self.slow_print(f"{Colors.GREEN}Correct! You won!{Colors.RESET}")
              break
            self.slow_print("Too low!" if number < secret else "Too high!")
          except ValueError:
            self.slow_print("Enter a number from 1 to 20.")
      else:
        self.slow_print("Choose 1, or type back.")

  def run_notes(self, arguments=""):
    notes_dir = os.path.join(self.storage_folder, "app", "notes", "files")
    os.makedirs(notes_dir, exist_ok=True)
    note_path = os.path.join(notes_dir, "notes.txt")
    if arguments:
      with open(note_path, "a", encoding="utf-8") as file:
        file.write(arguments + "\\n")
      self.slow_print(f"{Colors.GREEN}Note saved.{Colors.RESET}")
    elif os.path.exists(note_path):
      with open(note_path, "r", encoding="utf-8") as file:
        self.slow_print(file.read())
    else:
      self.slow_print("No notes yet. Use: notes <your text>")

  def run_litecode(self, arguments=""):
    """Run a LiteCode (.lite) file."""
    if not self.app_installed("litecode"):
      self.slow_print("litecode: install the app with 'app install litecode'")
      return
    filename = arguments.strip()
    if not filename:
      self.slow_print("Usage: litecode <file.lite>")
      return
    target = self.resolve_path(filename)
    if not os.path.isfile(target):
      # Convenience: look in litecode app files folder
      alt = os.path.join(self.storage_folder, "app", "litecode", "files", filename)
      if os.path.isfile(alt):
        target = alt
    if not os.path.isfile(target):
      self.slow_print(f"{Colors.RED}litecode: file not found: {filename}{Colors.RESET}")
      return
    if not target.lower().endswith(".lite"):
      self.slow_print(f"{Colors.RED}litecode: file must use .lite extension{Colors.RESET}")
      return
    try:
      with open(target, "r", encoding="utf-8") as file:
        lines = file.readlines()
    except OSError as error:
      self.slow_print(f"{Colors.RED}litecode: could not read file: {error}{Colors.RESET}")
      return

    for raw in lines:
      line = raw.rstrip("\n")
      stripped = line.strip()
      if not stripped or stripped.startswith("#") or stripped.startswith("//"):
        continue
      if stripped.lower().startswith("print "):
        value = stripped[6:].strip()
        if len(value) >= 2 and ((value[0] == '"' and value[-1] == '"') or (value[0] == "'" and value[-1] == "'")):
          value = value[1:-1]
        self.slow_print(value)
      else:
        self.slow_print(f"{Colors.RED}litecode: unknown statement: {stripped}{Colors.RESET}")
        return

  def run_serial(self):
    """Open Serial app (pygame UI) for reading/sending over COM ports."""
    if not self.app_installed("serial"):
      self.slow_print("serial: install the app with 'app install serial'")
      return
    try:
      import pygame as pg
    except ImportError:
      self.slow_print(
          f"{Colors.RED}serial: pygame is not installed. Run install.bat or "
          f"'python -m pip install pygame'{Colors.RESET}"
      )
      return
    try:
      import serial as pyserial
      from serial.tools import list_ports
    except ImportError:
      pyserial = None
      list_ports = None

    pg.init()
    width, height = 760, 480
    screen = pg.display.set_mode((width, height))
    pg.display.set_caption("LiteOS - Serial")
    font = pg.font.SysFont("consolas", 20)
    small = pg.font.SysFont("consolas", 16)
    clock = pg.time.Clock()

    def get_ports():
      if list_ports is None:
        return []
      try:
        return [p.device for p in list_ports.comports()]
      except Exception:
        return []

    ports = get_ports()
    port_text = ports[0] if ports else "COM3"
    baud_text = "9600"
    send_text = ""
    active = "port"  # port|baud|send
    log_lines = ["Serial ready. Pick COM, baud, then Connect."]
    connection = None
    scroll = 0

    def add_log(msg):
      for part in str(msg).splitlines() or [""]:
        log_lines.append(part)
      # keep log bounded
      del log_lines[:-200]

    def draw_button(rect, label, color=(60, 90, 130)):
      pg.draw.rect(screen, color, rect, border_radius=6)
      pg.draw.rect(screen, (180, 180, 180), rect, 2, border_radius=6)
      txt = font.render(label, True, (255, 255, 255))
      screen.blit(txt, (rect.x + (rect.w - txt.get_width()) // 2, rect.y + (rect.h - txt.get_height()) // 2))

    running = True
    while running:
      for event in pg.event.get():
        if event.type == pg.QUIT:
          running = False
        elif event.type == pg.KEYDOWN:
          if event.key == pg.K_ESCAPE:
            running = False
          elif event.key == pg.K_TAB:
            active = {"port": "baud", "baud": "send", "send": "port"}[active]
          elif event.key == pg.K_BACKSPACE:
            if active == "port":
              port_text = port_text[:-1]
            elif active == "baud":
              baud_text = baud_text[:-1]
            else:
              send_text = send_text[:-1]
          elif event.key == pg.K_RETURN:
            if active == "send" and send_text:
              if connection and getattr(connection, "is_open", False):
                try:
                  connection.write((send_text + "\n").encode("utf-8", errors="replace"))
                  add_log(f"> {send_text}")
                  send_text = ""
                except Exception as e:
                  add_log(f"Send error: {e}")
              else:
                add_log("Not connected.")
          else:
            ch = event.unicode
            if ch and ch.isprintable():
              if active == "port" and len(port_text) < 32:
                port_text += ch
              elif active == "baud" and (ch.isdigit() and len(baud_text) < 8):
                baud_text += ch
              elif active == "send" and len(send_text) < 120:
                send_text += ch
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
          mx, my = event.pos
          port_box = pg.Rect(120, 60, 200, 36)
          baud_box = pg.Rect(430, 60, 140, 36)
          send_box = pg.Rect(20, 420, 520, 40)
          connect_btn = pg.Rect(590, 58, 150, 40)
          read_btn = pg.Rect(560, 420, 80, 40)
          send_btn = pg.Rect(650, 420, 90, 40)
          refresh_btn = pg.Rect(590, 110, 150, 34)
          disconnect_btn = pg.Rect(590, 150, 150, 34)
          if port_box.collidepoint(mx, my):
            active = "port"
          elif baud_box.collidepoint(mx, my):
            active = "baud"
          elif send_box.collidepoint(mx, my):
            active = "send"
          elif refresh_btn.collidepoint(mx, my):
            ports = get_ports()
            add_log("Ports: " + (", ".join(ports) if ports else "(none found)"))
            if ports and port_text not in ports:
              port_text = ports[0]
          elif connect_btn.collidepoint(mx, my):
            if pyserial is None:
              add_log("pyserial not installed. Run install.bat or pip install pyserial.")
            else:
              try:
                if connection and getattr(connection, "is_open", False):
                  connection.close()
                baud = int(baud_text or "9600")
                connection = pyserial.Serial(port_text.strip(), baudrate=baud, timeout=0.1)
                add_log(f"Connected: {port_text.strip()} @ {baud}")
              except Exception as e:
                connection = None
                add_log(f"Connect error: {e}")
          elif disconnect_btn.collidepoint(mx, my):
            try:
              if connection and getattr(connection, "is_open", False):
                connection.close()
                add_log("Disconnected.")
              connection = None
            except Exception as e:
              add_log(f"Disconnect error: {e}")
              connection = None
          elif read_btn.collidepoint(mx, my):
            if connection and getattr(connection, "is_open", False):
              try:
                data = connection.read(4096)
                if data:
                  add_log("< " + data.decode("utf-8", errors="replace").rstrip())
                else:
                  add_log("(no data)")
              except Exception as e:
                add_log(f"Read error: {e}")
            else:
              add_log("Not connected.")
          elif send_btn.collidepoint(mx, my):
            if connection and getattr(connection, "is_open", False) and send_text:
              try:
                connection.write((send_text + "\n").encode("utf-8", errors="replace"))
                add_log(f"> {send_text}")
                send_text = ""
              except Exception as e:
                add_log(f"Send error: {e}")
            elif not (connection and getattr(connection, "is_open", False)):
              add_log("Not connected.")

      # auto-read small chunks
      if connection and getattr(connection, "is_open", False):
        try:
          waiting = getattr(connection, "in_waiting", 0)
          if waiting:
            data = connection.read(waiting)
            if data:
              add_log("< " + data.decode("utf-8", errors="replace").rstrip())
        except Exception:
          pass

      screen.fill((20, 24, 30))
      title = font.render("LiteOS Serial", True, (0, 255, 136))
      screen.blit(title, (20, 16))
      screen.blit(small.render("COM port:", True, (220, 220, 220)), (20, 66))
      screen.blit(small.render("Baud (bit):", True, (220, 220, 220)), (330, 66))

      port_box = pg.Rect(120, 60, 200, 36)
      baud_box = pg.Rect(430, 60, 140, 36)
      send_box = pg.Rect(20, 420, 520, 40)
      for rect, name, text in [(port_box, "port", port_text), (baud_box, "baud", baud_text), (send_box, "send", send_text)]:
        pg.draw.rect(screen, (45, 50, 60), rect, border_radius=4)
        pg.draw.rect(screen, (0, 200, 120) if active == name else (140, 140, 140), rect, 2, border_radius=4)
        screen.blit(font.render(text, True, (255, 255, 255)), (rect.x + 8, rect.y + 7))

      draw_button(pg.Rect(590, 58, 150, 40), "Connect")
      draw_button(pg.Rect(590, 110, 150, 34), "Refresh Ports", (70, 70, 90))
      draw_button(pg.Rect(590, 150, 150, 34), "Disconnect", (120, 60, 60))
      draw_button(pg.Rect(560, 420, 80, 40), "Read", (70, 90, 70))
      draw_button(pg.Rect(650, 420, 90, 40), "Send", (70, 90, 70))

      screen.blit(small.render("Tab=switch field  Enter=send  Esc=close", True, (170, 170, 170)), (20, 104))
      status = "Connected" if (connection and getattr(connection, "is_open", False)) else "Disconnected"
      screen.blit(small.render(f"Status: {status}", True, (200, 200, 120)), (330, 104))

      # log area
      log_rect = pg.Rect(20, 200, 720, 200)
      pg.draw.rect(screen, (10, 12, 16), log_rect, border_radius=4)
      pg.draw.rect(screen, (90, 90, 90), log_rect, 2, border_radius=4)
      visible = 8
      start = max(0, len(log_lines) - visible)
      for i, line in enumerate(log_lines[start:start + visible]):
        screen.blit(small.render(line[:95], True, (210, 210, 210)), (28, 208 + i * 22))

      pg.display.flip()
      clock.tick(30)

    try:
      if connection and getattr(connection, "is_open", False):
        connection.close()
    except Exception:
      pass
    pg.quit()
    self.slow_print(f"{Colors.GRAY}Serial app closed.{Colors.RESET}")

  def stop_web(self, arguments=""):
    if not self.app_installed("web-hosting"):
      self.slow_print(
          f"{Colors.RED}/stopweb: install web-hosting first{Colors.RESET}"
      )
      return
    requested_port = None
    if arguments.strip():
      try:
        requested_port = int(arguments.strip())
      except ValueError:
        self.slow_print("Usage: /stopweb [port]")
        return
    stopped = 0
    for port, (server, thread, project_number) in list(self.host_servers.items()):
      if requested_port is None or requested_port == port:
        server.shutdown()
        server.server_close()
        del self.host_servers[port]
        self.slow_print(
            f"{Colors.GREEN}[  OK  ]{Colors.RESET} Stopped project "
            f"{project_number} on port {port}"
        )
        stopped += 1
    if not stopped:
      self.slow_print("No matching LiteOS web server is running.")

  def start_host(self, arguments):
    """Serve a numbered web-hosting project in the background."""
    if not self.app_installed("web-hosting"):
      self.slow_print(
          f"{Colors.RED}/host: install web-hosting first "
          f"with 'app install web-hosting'{Colors.RESET}"
      )
      return
    parts = arguments.split()
    if len(parts) != 2:
      self.slow_print(
          f"{Colors.RED}Usage: /host <port> <project_number>{Colors.RESET}"
      )
      return

    try:
      port = int(parts[0])
      project_number = int(parts[1])
    except ValueError:
      self.slow_print(
          f"{Colors.RED}/host: port and project number must be numbers{Colors.RESET}"
      )
      return

    if not 1 <= port <= 65535:
      self.slow_print(f"{Colors.RED}/host: port must be 1-65535{Colors.RESET}")
      return
    if project_number < 1:
      self.slow_print(
          f"{Colors.RED}/host: project number must be 1 or higher{Colors.RESET}"
      )
      return

    project_dir = os.path.join(
        self.storage_folder, "app", "web-hosting", str(project_number)
    )
    index_file = os.path.join(project_dir, "index.html")

    if not os.path.isdir(project_dir):
      self.slow_print(
          f"{Colors.RED}Project {project_number} does not exist. "
          f"Create it under os/app/web-hosting/{project_number}/{Colors.RESET}"
      )
      return
    if not os.path.isfile(index_file):
      self.slow_print(
          f"{Colors.RED}Project {project_number} has no index.html file{Colors.RESET}"
      )
      return
    if port in self.host_servers:
      self.slow_print(
          f"{Colors.YELLOW}A LiteOS website is already hosted on port {port}{Colors.RESET}"
      )
      return

    try:
      handler = functools.partial(
          http.server.SimpleHTTPRequestHandler,
          directory=project_dir
      )
      server = http.server.ThreadingHTTPServer(("0.0.0.0", port), handler)
      server.daemon_threads = True
      thread = threading.Thread(target=server.serve_forever, daemon=True)
      thread.start()
      self.host_servers[port] = (server, thread, project_number)

      self.slow_print(
          f"{Colors.GREEN}[  OK  ]{Colors.RESET} Hosting project "
          f"{project_number} on port {port}"
      )
      self.slow_print(f"Local URL: http://127.0.0.1:{port}")
      self.slow_print(
          "The server is listening on your network interfaces too. "
          "Use your PC's local IP to open it from another device."
      )
      self.slow_print("Keep LiteOS running while the website is hosted.")
    except OSError as error:
      self.slow_print(
          f"{Colors.RED}[ FAIL ] Could not start web server: {error}{Colors.RESET}"
      )

  def resolve_path(self, target):
    # Support '~' as the root of the 'os' folder
    if target == "~" or target == "/":
      return self.storage_folder
    if target.startswith("~/"):
      target = os.path.join(self.storage_folder, target[2:])
    else:
      target = os.path.join(self.current_dir, target)

    resolved = os.path.abspath(target)
    # Prevent escaping outside the 'os' storage directory
    if os.path.commonpath([self.storage_folder, resolved]) != self.storage_folder:
      return self.storage_folder
    return resolved

  def get_prompt_path(self):
    rel = os.path.relpath(self.current_dir, self.storage_folder)
    return "~" if rel == "." else f"~/{rel.replace(os.sep, '/')}"

  def clear_screen(self):
    os.system("cls" if os.name == "nt" else "clear")

  def get_uptime(self):
    elapsed = int(time.time() - self.boot_time)
    mins, secs = divmod(elapsed, 60)
    hours, mins = divmod(mins, 60)
    return f"{hours}h {mins}m {secs}s"

  def run_cube(self):
    if pygame is None:
      self.slow_print(
          f"{Colors.RED}Error: pygame is not installed. Run 'pip install pygame'"
          f" first.{Colors.RESET}"
      )
      return

    self.slow_print(
        f"{Colors.CYAN}Launching 3D Cube renderer (Close window or press ESC to"
        f" return)...{Colors.RESET}"
    )
    pygame.init()
    width, height = 600, 500
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("LiteOS - /cube (3D Renderer)")
    clock = pygame.time.Clock()

    vertices = list(itertools.product([-1, 1], repeat=3))
    edges = []
    for i in range(8):
      for j in range(i + 1, 8):
        if sum(1 for a, b in zip(vertices[i], vertices[j]) if a != b) == 1:
          edges.append((i, j))

    angle_x = 0.0
    angle_y = 0.0
    angle_z = 0.0
    running_cube = True

    while running_cube:
      for event in pygame.event.get():
        if event.type == pygame.QUIT:
          running_cube = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
          running_cube = False

      screen.fill((15, 18, 25))

      projected_points = []
      for x, y, z in vertices:
        y1 = y * math.cos(angle_x) - z * math.sin(angle_x)
        z1 = y * math.sin(angle_x) + z * math.cos(angle_x)
        x2 = x * math.cos(angle_y) + z1 * math.sin(angle_y)
        z2 = -x * math.sin(angle_y) + z1 * math.cos(angle_y)
        x3 = x2 * math.cos(angle_z) - y1 * math.sin(angle_z)
        y3 = x2 * math.sin(angle_z) + y1 * math.cos(angle_z)

        distance = 4
        factor = 320 / (distance + z2)
        px = int(x3 * factor + width // 2)
        py = int(y3 * factor + height // 2)
        projected_points.append((px, py))

      for start, end in edges:
        pygame.draw.line(
            screen,
            (0, 255, 136),
            projected_points[start],
            projected_points[end],
            2,
        )
      for point in projected_points:
        pygame.draw.circle(screen, (255, 255, 255), point, 4)

      pygame.display.flip()
      angle_x += 0.02
      angle_y += 0.03
      angle_z += 0.01
      clock.tick(60)

    pygame.quit()
    self.slow_print(f"{Colors.GRAY}Process /cube terminated.{Colors.RESET}")

  def boot(self):
    self.clear_screen()
    ok = f"[{Colors.GREEN}  OK  {Colors.RESET}]"
    warn = f"[{Colors.YELLOW} WARN {Colors.RESET}]"

    # LiteOS startup banner
    print(f"{Colors.CYAN}{Colors.BOLD}")
    print("  _      _ _        ____   ____  ")
    print(" | |    (_) |_ ___ / ___| / ___| ")
    print(" | |    | | __/ _ \\___ \\| |     ")
    print(" | |___ | | ||  __/___) | |___  ")
    print(" |_____| |_|\\__\\___|____/ \\____|")
    print(f"{Colors.RESET}")

    self.slow_print(
        f"Starting {Colors.BOLD}{self.os_name}{Colors.RESET} "
        f"version {Colors.CYAN}{self.version}{Colors.RESET}..."
    )

    # Startup checks and simulated service initialization
    startup_steps = [
        ("Initializing LiteOS kernel", 0.8),
        ("Checking system environment", 0.5),
        ("Detecting Python runtime", 0.5),
        ("Preparing system directories", 0.5),
        ("Mounting virtual storage: ./os", 1.0),
        ("Checking storage access", 0.5),
        ("Loading user profile: admin", 0.5),
        ("Setting hostname: liteos", 0.4),
        ("Initializing terminal colors", 0.4),
        ("Preparing command shell", 0.7),
        ("Loading built-in commands", 0.6),
        ("Checking optional graphics engine", 0.5),
        ("Starting LiteOS services", 0.7),
        ("Finalizing startup", 0.5),
    ]

    for label, duration in startup_steps:
      self.progress_bar(f"{ok} {label}", duration=duration)

    # Install missing optional dependencies on startup.
    self.slow_print(f"{Colors.CYAN}Checking required packages...{Colors.RESET}")
    self.install_dependencies()

    # Informational startup messages
    self.slow_print(f"{ok} System environment ready")
    self.slow_print(f"{ok} User session initialized")
    self.slow_print(f"{ok} Virtual filesystem ready")
    self.slow_print(f"{ok} Terminal is ready")
    if pygame is None:
      self.slow_print(
          f"{warn} Pygame is not installed. The /cube command will be unavailable."
      )
      self.slow_print("      Install it with: pip install pygame")
    else:
      self.slow_print(f"{ok} Pygame graphics engine detected")

    print(f"\n{Colors.GRAY}{'-' * 58}{Colors.RESET}")
    self.slow_print(f"{Colors.GREEN}SYSTEM INFORMATION{Colors.RESET}")
    print(f"  OS name       : {self.os_name}")
    print(f"  Version       : {self.version}")
    print(f"  Hostname      : {self.hostname}")
    print(f"  User          : {self.user}")
    print(f"  Python        : {sys.version.split()[0]}")
    print(f"  Platform      : {sys.platform}")
    print(f"  Storage       : {self.storage_folder}")
    print(f"  Working dir   : {self.get_prompt_path()}")
    print(f"  3D renderer   : {'Pygame available' if pygame else 'Not installed'}")
    print(f"  Shell         : liteos-sh 5.2")
    print(f"{Colors.GRAY}{'-' * 58}{Colors.RESET}")

    self.slow_print(
        f"Welcome to {Colors.CYAN}{self.os_name} {self.version}{Colors.RESET}!"
    )
    self.slow_print(
        f"Type {Colors.YELLOW}help{Colors.RESET} to view all commands, "
        f"or {Colors.YELLOW}neofetch{Colors.RESET} for system details.\n"
    )

  def run(self):
    self.boot()
    while self.running:
      try:
        path_str = self.get_prompt_path()
        prompt = (
            f"{Colors.GREEN}{Colors.BOLD}{self.user}@{self.hostname}{Colors.RESET}:"
            f"{Colors.BLUE}{Colors.BOLD}{path_str}{Colors.RESET}$ "
        )
        raw_input = input(prompt).strip()
        if not raw_input:
          continue

        # Replay the command with typing animation before executing
        self.slow_print(f"{Colors.GRAY}> {raw_input}{Colors.RESET}")

        parts = raw_input.split(" ", 1)
        cmd = parts[0].lower()
        args = parts[1].strip() if len(parts) > 1 else ""

        self.execute(cmd, args)

      except KeyboardInterrupt:
        print("^C")
        self.slow_print("Use 'exit' to poweroff.")

  def execute(self, cmd, args):
    if cmd == "help":
      lines = [
          f"{Colors.CYAN}LiteOS {self.version} commands{Colors.RESET}",
          "help              - Display this help list",
          "ls                - List directory contents",
          "pwd               - Print current working directory",
          "cd <dir>          - Change directory",
          "mkdir <dir>       - Create a directory",
          "rmdir <dir>       - Remove an empty directory",
          "cat <file>        - Read a file",
          "touch <file>      - Create an empty file",
          "nano <file>       - Write text to a file",
          "rm <target>       - Remove a file or directory with -r",
          "date              - Print system date and time",
          "whoami            - Print current user",
          "uname -a          - Print system information",
          "neofetch          - Display LiteOS system information",
          "app install <name> - Install an app",
          "app list          - List installed apps",
          "app delete <name> - Delete an installed app",
          "/cube             - Launch the 3D cube renderer",
          "clear             - Clear the terminal",
          "exit              - Shut down LiteOS",
      ]
      if self.app_installed("web-hosting"):
        lines.extend([
            "/host <port> <project> - Start a website project",
            "/stopweb [port]       - Stop hosted website(s)",
        ])
      if self.app_installed("calc"):
        lines.append("calc [expression] - Open the calculator")
      if self.app_installed("games"):
        lines.append("games             - Open LiteOS games")
      if self.app_installed("notes"):
        lines.append("notes [text]      - Read or save notes")
      if self.app_installed("litecode"):
        lines.append("litecode <file>   - Run a .lite LiteCode program")
      if self.app_installed("serial"):
        lines.append("serial            - Open Serial (COM) app")
      self.slow_print("\n".join(lines))

    elif cmd == "pwd":
      self.slow_print(self.get_prompt_path().replace("~", "/home/admin"))

    elif cmd == "mkdir":
      if not args:
        self.slow_print(f"{Colors.RED}mkdir: missing operand{Colors.RESET}")
        return
      target_path = self.resolve_path(args)
      if os.path.exists(target_path):
        self.slow_print(
            f"{Colors.RED}mkdir: cannot create directory '{args}': File"
            f" exists{Colors.RESET}"
        )
      else:
        os.makedirs(target_path)
        self.slow_print(f"created directory '{Colors.BLUE}{args}{Colors.RESET}'")

    elif cmd == "rmdir":
      if not args:
        self.slow_print(f"{Colors.RED}rmdir: missing operand{Colors.RESET}")
        return
      target_path = self.resolve_path(args)
      if target_path == self.storage_folder:
        self.slow_print(f"{Colors.RED}rmdir: cannot remove root directory{Colors.RESET}")
      elif not os.path.exists(target_path):
        self.slow_print(
            f"{Colors.RED}rmdir: failed to remove '{args}': No such file or"
            f" directory{Colors.RESET}"
        )
      elif not os.path.isdir(target_path):
        self.slow_print(
            f"{Colors.RED}rmdir: failed to remove '{args}': Not a"
            f" directory{Colors.RESET}"
        )
      elif os.listdir(target_path):
        self.slow_print(
            f"{Colors.RED}rmdir: failed to remove '{args}': Directory not"
            f" empty{Colors.RESET}"
        )
      else:
        os.rmdir(target_path)
        self.slow_print(f"removed directory '{args}'")

    elif cmd == "cd":
      target = args if args else "~"
      target_path = self.resolve_path(target)
      if not os.path.exists(target_path):
        self.slow_print(
            f"{Colors.RED}bash: cd: {args}: No such file or"
            f" directory{Colors.RESET}"
        )
      elif not os.path.isdir(target_path):
        self.slow_print(
            f"{Colors.RED}bash: cd: {args}: Not a directory{Colors.RESET}"
        )
      else:
        self.current_dir = target_path

    elif cmd in ("ls", "dir"):
      items = sorted(os.listdir(self.current_dir))
      if not items:
        self.slow_print(f"{Colors.GRAY}(empty directory){Colors.RESET}")
      else:
        output = list()
        for name in items:
          full_path = os.path.join(self.current_dir, name)
          if os.path.isdir(full_path):
            output.append(f"{Colors.BLUE}{Colors.BOLD}{name}/{Colors.RESET}")
          else:
            size = os.path.getsize(full_path)
            output.append(f"{name} {Colors.GRAY}({size}B){Colors.RESET}")
        self.slow_print("  ".join(output))

    elif cmd == "cat":
      if not args:
        self.slow_print(f"{Colors.RED}cat: missing file operand{Colors.RESET}")
        return
      target_path = self.resolve_path(args)
      if os.path.isdir(target_path):
        self.slow_print(
            f"{Colors.RED}cat: {args}: Is a directory{Colors.RESET}"
        )
      elif os.path.exists(target_path):
        with open(target_path, "r", encoding="utf-8") as f:
          content = f.read()
        self.slow_print(content)
      else:
        self.slow_print(
            f"{Colors.RED}cat: {args}: No such file or directory{Colors.RESET}"
        )

    elif cmd == "touch":
      if not args:
        self.slow_print(
            f"{Colors.RED}touch: missing file operand{Colors.RESET}"
        )
        return
      target_path = self.resolve_path(args)
      if not os.path.exists(target_path):
        with open(target_path, "w", encoding="utf-8") as f:
          pass
      self.slow_print(f"touched '{args}'")

    elif cmd in ("nano", "write"):
      if not args:
        self.slow_print(f"{Colors.RED}{cmd}: missing file operand{Colors.RESET}")
        return
      target_path = self.resolve_path(args)
      if os.path.isdir(target_path):
        self.slow_print(
            f"{Colors.RED}{cmd}: {args}: Is a directory{Colors.RESET}"
        )
        return
      content = input(
          f"{Colors.YELLOW}[GNU nano]{Colors.RESET} Enter text for {args}: "
      )
      self.progress_bar(f"Writing {args}", duration=1.2)
      with open(target_path, "w", encoding="utf-8") as f:
        f.write(content)
      self.slow_print(f"{Colors.GREEN}[ Wrote 1 line to {args} ]{Colors.RESET}")

    elif cmd == "rm":
      if not args:
        self.slow_print(f"{Colors.RED}rm: missing operand{Colors.RESET}")
        return
      recursive = False
      target_arg = args
      if args.startswith("-r "):
        recursive = True
        target_arg = args[3:].strip()

      target_path = self.resolve_path(target_arg)
      if target_path == self.storage_folder:
        self.slow_print(
            f"{Colors.RED}rm: cannot remove root directory{Colors.RESET}"
        )
      elif not os.path.exists(target_path):
        self.slow_print(
            f"{Colors.RED}rm: cannot remove '{target_arg}': No such file or"
            f" directory{Colors.RESET}"
        )
      elif os.path.isdir(target_path):
        if recursive:
          shutil.rmtree(target_path)
          if not os.path.exists(self.current_dir):
            self.current_dir = self.storage_folder
          self.slow_print(f"removed directory '{target_arg}'")
        else:
          self.slow_print(
              f"{Colors.RED}rm: cannot remove '{target_arg}': Is a directory"
              f" (use -r){Colors.RESET}"
          )
      else:
        os.remove(target_path)
        self.slow_print(f"removed '{target_arg}'")

    elif cmd == "echo":
      self.slow_print(args)

    elif cmd == "date":
      now = datetime.datetime.now().strftime("%a %b %d %H:%M:%S %Z %Y")
      self.slow_print(now)

    elif cmd == "whoami":
      self.slow_print(self.user)

    elif cmd in ("uname", "sysinfo"):
      py_ver = sys.version.split()[0]
      self.slow_print(
          f"Linux {self.hostname} {self.version}-liteos #1 SMP Python {py_ver}"
          " x86_64 GNU/Linux"
      )

    elif cmd == "neofetch":
      file_count = sum(
          len(files) for _, _, files in os.walk(self.storage_folder)
      )
      py_ver = sys.version.split()[0]
      c = Colors.CYAN
      g = Colors.GREEN
      b = Colors.BOLD
      r = Colors.RESET
      logo_and_info = (
          f"\n{b}{c}LiteOS{r}        {b}{g}{self.user}{r}@{b}{g}{self.hostname}{r}\n"
          f"{c}+------+{r}       ------------\n"
          f"{c}/      /|{r}       {b}{c}OS:{r} {self.os_name} {self.version} x86_64\n"
          f"{c}+------+ |{r}       {b}{c}Kernel:{r} Python {py_ver}\n"
          f"{c}|      | +{r}       {b}{c}Uptime:{r} {self.get_uptime()}\n"
          f"{c}|      |/{r}        {b}{c}Shell:{r} liteos-sh 5.2\n"
          f"{c}+------+{r}         {b}{c}Storage:{r} ./os ({file_count} total files)\n"
          f"                 {b}{c}Renderer:{r} Pygame 3D Engine\n"
      )
      self.slow_print(logo_and_info)

    elif cmd == "app":
      app_parts = args.split(maxsplit=1)
      action = app_parts[0].lower() if app_parts else ""
      app_name = app_parts[1].strip() if len(app_parts) > 1 else ""
      if action == "install":
        self.install_app(app_name)
      elif action == "list":
        self.list_apps()
      elif action == "delete":
        self.delete_app(app_name)
      else:
        self.slow_print(
            "Usage: app install <name> | app list | app delete <name>"
        )
        self.slow_print("Available apps: web-hosting, games, calc, notes, litecode, serial")

    elif cmd == "/host":
      if self.app_installed("web-hosting"):
        self.start_host(args)
      else:
        self.slow_print("Command unavailable: install web-hosting first.")

    elif cmd == "/stopweb":
      if self.app_installed("web-hosting"):
        self.stop_web(args)
      else:
        self.slow_print("Command unavailable: install web-hosting first.")

    elif cmd == "calc":
      if self.app_installed("calc"):
        self.calculator(args)
      else:
        self.slow_print("calc: install the app with 'app install calc'")

    elif cmd == "games":
      if self.app_installed("games"):
        self.play_games()
      else:
        self.slow_print("games: install the app with 'app install games'")

    elif cmd == "notes":
      if self.app_installed("notes"):
        self.run_notes(args)
      else:
        self.slow_print("notes: install the app with 'app install notes'")

    elif cmd == "litecode":
      self.run_litecode(args)

    elif cmd == "serial":
      self.run_serial()

    elif cmd == "/cube":
      self.run_cube()

    elif cmd in ("clear", "cls"):
      self.clear_screen()

    elif cmd in ("exit", "poweroff"):
      ok = f"[{Colors.GREEN}  OK  {Colors.RESET}]"

      self.slow_print("LiteOS is shutting down...")

      for port, (server, thread, project_number) in list(self.host_servers.items()):
        self.slow_print(
            f"Stopping web-hosting project {project_number} on port {port}"
        )
        server.shutdown()
        server.server_close()
        del self.host_servers[port]

      shutdown_steps = [
          ("Stopping user session", 0.4),
          ("Closing command shell", 0.4),
          ("Stopping LiteOS services", 0.5),
          ("Flushing virtual storage", 0.5),
          ("Unmounting virtual storage: ./os", 0.5),
          ("Releasing system resources", 0.4),
          ("Cleaning up terminal", 0.4),
      ]

      for label, duration in shutdown_steps:
        self.progress_bar(f"{ok} {label}", duration=duration)

      self.slow_print(f"{ok} All processes stopped")
      self.slow_print(f"{ok} Reached target Shutdown.")
      self.slow_print(
          f"{Colors.CYAN}{Colors.BOLD}LiteOS is now powered off.{Colors.RESET}"
      )
      self.running = False

    else:
      self.slow_print(
          f"{Colors.RED}bash: {cmd}: command not found{Colors.RESET}"
      )


if __name__ == "__main__":
  system = LiteOS()
  system.run()






