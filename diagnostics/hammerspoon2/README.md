# Keyball mouse watcher for Hammerspoon 2

`init.js` records mouse movement, dragging, button state, and scroll events with timestamps, plus each event's source PID. It does not record keyboard input and does not generate or suppress input events.

The log is written to `~/Library/Logs/keyball-mouse-events.log`. Five-second heartbeat entries contain pointer coordinates, mouse count, movement and drag event totals, and currently held mouse buttons. Event source PID `0` means hardware input; a nonzero PID identifies an app that posted the event. If the pointer stays at a screen edge while movement or drag counts rise, macOS is receiving motion while the visible pointer is pinned. If the counts stop, no movement events are reaching Hammerspoon's event tap.

## Activate

In Hammerspoon 2, use the menu bar icon's **Open Config** command. Replace the contents of the opened `init.js` with this file, save it, then choose **Reload Config**. The default config directory is usually `~/.config/Hammerspoon2/`, but use the path opened by the app.

Allow Hammerspoon 2 in macOS privacy settings. On macOS 27.3 and later, look under **System & App Protection Override**; on earlier versions, look under **Accessibility**. The watcher uses a listen-only event tap, so it observes mouse input without changing it.

To inspect the log in Terminal:

```sh
tail -f "$HOME/Library/Logs/keyball-mouse-events.log"
```
