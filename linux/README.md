# Clickless for Linux

This folder contains the original Linux X11 version of Clickless.

It uses:

- GTK 3 for the transparent grid overlay
- `evdev` and `uinput` for keyboard capture and forwarding
- `xdotool` for mouse movement, clicking, scrolling, and dragging

## Install

```bash
./install.sh
```

## Run

```bash
./run.sh
```

This starts Clickless in the background, so it keeps running after you close the terminal.
Logs are written to `~/.local/state/clickless/linux.log`.

## Requirements

- Linux with X11
- Python 3.10+
- GTK 3 and PyGObject
- `xdotool`
- Keyboard input access, usually by being in the `input` group

## Keys

| Key | Action |
|-----|--------|
| Shift tap | Show grid on current monitor; tap again for recently used monitors |
| Ctrl tap | Toggle free mouse mode |
| A-Z first letter | Filter grid to matching row |
| A-Z second letter | Jump cursor to that cell |
| I / K / J / L | Refine cursor position |
| S / D / F | Speed boost in free mode |
| A | Slow down in free mode |
| g g / G | Scroll to top / bottom in free mode (vim-style) |
| Space | Click |
| T (free mode) | Hold the left mouse button; press again to release |
| Backspace | Undo last grid key |
| Escape | Close overlay / exit mode |
| Both Shift keys for 1 second | Emergency ungrab and exit |

The grid remembers which monitors you use while Clickless is running. For example,
after moving from monitor 2 to monitor 3, Shift opens the grid on monitor 3 and the
next tap returns it to monitor 2. Further taps visit the other monitors, then close
the grid. Merely previewing a monitor does not change this order. The memory resets
when Clickless restarts.

## Select a screenshot area

**Linux only:** the macOS version does not yet include the **T → move → Space**
screenshot shortcut. See the [platform comparison](../README.md#platform-differences).

1. Start your screenshot tool's area selection.
2. Tap **Ctrl** to enable free mouse mode.
3. Use **I / K / J / L** (up / down / left / right) to reach the first corner.
4. Press **T** once. The left mouse button stays held after you release the key.
5. Move to the opposite corner with **I / K / J / L**. Hold **A** to move slowly.
6. Press **Space** to release the button and exit free mode. Confirm the capture
   in your screenshot tool if needed.

The indicator says **LEFT HELD - Space: release** while the button is held.
You can pause without holding any keys; the free-mode idle timeout is suspended
until you release the button. **T** also releases it while keeping free mode on.
**Ctrl** or **Escape** exits free mode and releases any held button. Stopping
Clickless or using its emergency exit also releases the button.

## Config

Edit `config.yaml` in this folder, then restart Clickless.
