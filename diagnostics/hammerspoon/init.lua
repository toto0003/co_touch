-- Keyball mouse event watcher. Logs only mouse events and pointer coordinates.
local logPath = os.getenv("HOME") .. "/Library/Logs/keyball-mouse-events.log"
local lastMoveLog = 0
local moveEvents = 0

local function logLine(message)
    local file, err = io.open(logPath, "a")
    if not file then
        hs.printf("Keyball mouse watcher: cannot open log: %s", err or "unknown error")
        return
    end
    file:write(os.date("%Y-%m-%d %H:%M:%S "), message, "\n")
    file:close()
end

local eventTypes = hs.eventtap.event.types
local eventNames = {}
for name, code in pairs(eventTypes) do
    if type(name) == "string" and type(code) == "number" then
        eventNames[code] = name
    end
end

local watchedTypes = {
    eventTypes.mouseMoved,
    eventTypes.leftMouseDown,
    eventTypes.leftMouseUp,
    eventTypes.rightMouseDown,
    eventTypes.rightMouseUp,
    eventTypes.otherMouseDown,
    eventTypes.otherMouseUp,
    eventTypes.scrollWheel,
}

logLine("monitor_started log=" .. logPath)

local watcher = hs.eventtap.new(watchedTypes, function(event)
    local kind = eventNames[event:getType()] or tostring(event:getType())
    local point = event:location()
    local now = hs.timer.secondsSinceEpoch()

    -- Mouse motion can generate many events; one coordinate sample per second
    -- is enough to see whether movement reaches macOS without growing the log fast.
    if kind == "mouseMoved" then
        moveEvents = moveEvents + 1
        if now - lastMoveLog >= 1 then
            logLine(string.format("mouseMoved x=%.0f y=%.0f", point.x, point.y))
            lastMoveLog = now
        end
    else
        logLine(string.format("%s x=%.0f y=%.0f", kind, point.x, point.y))
    end
    return false
end)

watcher:start()

local heartbeat = hs.timer.doEvery(5, function()
    local point = hs.mouse.absolutePosition()
    local count = hs.mouse.count()
    logLine(string.format("heartbeat x=%.0f y=%.0f mouse_count=%d mouse_move_events=%d", point.x, point.y, count, moveEvents))
end)

hs.printf("Keyball mouse watcher logging to %s", logPath)
