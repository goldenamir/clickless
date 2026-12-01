# Clickless for macOS

This folder contains the macOS version of Clickless.

It uses:

- AppKit for the transparent grid overlay
- Quartz for mouse movement, clicking, scrolling, and global keyboard events
- PyObjC for Python bindings to macOS frameworks

## Platform differences

The new **T → move → Space** screenshot hold-and-release shortcut is currently
available in the [Linux version only](../linux/README.md#select-a-screenshot-area).
It has not been implemented or tested on macOS. See the
[platform comparison](../README.md#platform-differences) for the controls that differ.

## Install

```bash
./install.sh
```

The installer uses Poetry for Python dependency management.

## Required Permission

Enable Accessibility access for the terminal or app that runs Clickless:

```text
System Settings -> Privacy & Security -> Accessibility
```

If key events are still not received, also enable the same app under Input Monitoring.

## Run

Foreground:

```bash
./run.sh
```

Background with launchd:

```bash
./start_background.sh
```

Stop the background job:

```bash
./stop.sh
```

## Keys

| Key | Action |
|-----|--------|
| Shift tap | Show/cycle grid overlay |
| Fn/Globe hold | Toggle free mouse mode |
| I / J / K / L | Move/refine cursor |
| S / D / F | Speed boost in free mode |
| A | Slow down in free mode |
| g g / G | Scroll to top / bottom in free mode (vim-style) |
| Space | Click |
| Escape | Close overlay / exit mode |
| Both Shift keys for 1 second | Emergency stop |

## Speed

Free-mode speed is configured in `config.yaml`:

```yaml
behavior:
  free_mode:
    base_move_speed: 8
    movement_easing_factor: 0.28
    toggle_hold_ms: 350
```

Increase `base_move_speed` for a faster cursor, or decrease it for a slower cursor, then restart Clickless.
