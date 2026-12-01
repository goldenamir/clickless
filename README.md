# Clickless

Free keyboard-driven mouse control for Linux and macOS. Inspired by [Mouseless](https://www.mouseless.click) and [mousemaster](https://github.com/petoncle/mousemaster).

## Platform differences

The repository contains separate Linux and macOS implementations:

| Detail | Linux | macOS |
|--------|-------|-------|
| Code and guide | [linux/](linux/README.md) | [macos/](macos/README.md) |
| Platform integration | X11, GTK 3, evdev/uinput, xdotool | AppKit, Quartz, PyObjC |
| Toggle free mouse mode | Tap **Ctrl** | Hold **Fn/Globe** |
| Move the pointer in free mode | **I / K / J / L** (up / down / left / right) | **I / K / J / L** (up / down / left / right) |
| New screenshot selection shortcut | **T** holds the left button; move with **I/J/K/L**; **Space** releases and exits free mode | The new **T → move → Space** shortcut has not been implemented |

**The new screenshot hold-and-release shortcut is Linux only.** It was tested
on Linux X11 with Flameshot. It has not been ported or tested on macOS.
See the [Linux screenshot instructions](linux/README.md#select-a-screenshot-area).

The reference below describes the Linux version. For macOS setup, permissions,
and controls, use the [macOS guide](macos/README.md).

## Features (Linux)

- **Grid overlay** — Shift tap to activate. Type 2-letter label to jump cursor to that cell. Then IJKL to refine position. Space to click.
- **Free mode** — Ctrl tap to activate. IJKL for continuous mouse movement with easing. Space to click.
- **Multi-monitor** — Shift tap cycles monitors while overlay is open.
- **Mouse actions** — Shift+Space right-clicks at the selected grid cell. In free mode, R right-clicks and T holds or releases the left mouse button.
- **Scrolling** — Arrow keys scroll while overlay is open. M/, in free mode; `gg` / `G` jump to top / bottom like Vim.

## Install

```bash
cd linux
./install.sh
```

## Run

```bash
./run.sh
```

## Safety

Hold **both Shift keys** for 1 second to emergency ungrab the keyboard and exit.

## Keys (Grid Overlay)

| Key | Action |
|-----|--------|
| Shift tap | Show/cycle monitor |
| A-Z (1st letter) | Filter grid to matching row |
| A-Z (2nd letter) | Jump cursor to that cell |
| I / K / J / L | Refine: shrink up / down / left / right |
| Space | Click at cursor position |
| Backspace | Undo last keystroke |
| Escape | Close overlay |

## Keys (Free Mode)

| Key | Action |
|-----|--------|
| Ctrl tap | Toggle free mode |
| I / K / J / L | Move mouse: up / down / left / right |
| S / D / F | Speed boost (stackable) |
| A | Slow down |
| M / , | Scroll up / down |
| g g | Scroll to top (vim-style) |
| G (Shift+g) | Scroll to bottom (vim-style) |
| T | Hold the left mouse button; press again to release |
| Space | Click + exit, or release a held drag + exit |

## Requirements

- Linux with X11
- Python 3.10+
- GTK 3, PyGObject, xdotool

## License

MIT
