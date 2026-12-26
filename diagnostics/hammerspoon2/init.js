// Keyball mouse event watcher for Hammerspoon 2.
// Logs mouse input only; it does not record keyboard events or generate input.
const logPath = "~/Library/Logs/keyball-mouse-events.log"
let moveEvents = 0
let dragEvents = 0
let lastMoveLog = 0

function timestamp() {
    const d = new Date()
    const pad = (n) => String(n).padStart(2, "0")
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ` +
        `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

function logLine(message) {
    if (!hs.fs.append(logPath, `${timestamp()} ${message}\n`)) {
        console.error(`Keyball mouse watcher: cannot append log: ${JSON.stringify(hs.fs.lastError)}`)
    }
}

// Ask macOS for permission before starting the event tap. Checking alone does
// not add Hammerspoon to the privacy list or show the permission prompt.
if (!hs.permissions.checkAccessibility()) {
    hs.permissions.requestAccessibility()
}
logLine(`monitor_started accessibility=${hs.permissions.checkAccessibility()}`)

const eventTypes = hs.eventtap.eventTypes
const watchedTypes = [
    eventTypes.mouseMoved,
    eventTypes.leftMouseDown,
    eventTypes.leftMouseUp,
    eventTypes.leftMouseDragged,
    eventTypes.rightMouseDown,
    eventTypes.rightMouseUp,
    eventTypes.rightMouseDragged,
    eventTypes.otherMouseDown,
    eventTypes.otherMouseUp,
    eventTypes.otherMouseDragged,
    eventTypes.scrollWheel,
]

const mouseWatcher = hs.eventtap.addWatcher(watchedTypes, (event) => {
    const point = event.location ?? hs.mouse.absolutePosition()
    if (event.name === "mouseMoved" || event.name?.endsWith("MouseDragged")) {
        if (event.name === "mouseMoved") moveEvents += 1
        else dragEvents += 1
        const now = Date.now()
        // Limit coordinate rows to one per second while retaining every event in the counter.
        if (now - lastMoveLog >= 1000) {
            logLine(`${event.name} x=${Math.round(point.x)} y=${Math.round(point.y)} sourcePID=${event.sourcePID}`)
            lastMoveLog = now
        }
    } else if (event.name === "scrollWheel") {
        logLine(`scrollWheel x=${Math.round(point.x)} y=${Math.round(point.y)} deltaX=${event.scrollingDeltaX} deltaY=${event.scrollingDeltaY} sourcePID=${event.sourcePID}`)
    } else {
        logLine(`${event.name ?? `type_${event.code}`} x=${Math.round(point.x)} y=${Math.round(point.y)} button=${event.buttonNumber ?? "-"} sourcePID=${event.sourcePID}`)
    }
}, true)

mouseWatcher.start()

const heartbeat = hs.timer.doEvery(5, () => {
    const point = hs.mouse.absolutePosition()
    const buttons = hs.eventtap.checkMouseButtons()
    const pressed = Object.keys(buttons).filter((name) => buttons[name]).join(",") || "none"
    logLine(`heartbeat x=${Math.round(point.x)} y=${Math.round(point.y)} mouse_count=${hs.mouse.count()} mouse_move_events=${moveEvents} mouse_drag_events=${dragEvents} buttons=${pressed}`)
})

console.log(`Keyball mouse watcher logging to ${logPath}`)
