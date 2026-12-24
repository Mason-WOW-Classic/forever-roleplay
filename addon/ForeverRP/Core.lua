-- No chat events, networking, clipboard API, timers, saved drafts or send calls.
local _, RP = ...
RP.version = "0.10.0"
RP.prefix = "WOWRP/3\nReal DonaldTrump\n"
RP.desktopPrefix = "WOWRP/4\nReal DonaldTrump\n"
RP.gamePrefix = "WOWRP/5\nReal DonaldTrump\n"

-- Omit restricted values before inspecting, comparing or formatting them.
function RP.PublicValue(fn, ...)
    if type(fn) ~= "function" then return nil end
    local ok, value = pcall(fn, ...)
    if not ok then return nil end
    if type(issecretvalue) == "function" then
        local checked, secret = pcall(issecretvalue, value)
        if not checked or secret ~= false then return nil end
    end
    return value
end

function RP.Trim(text)
    return (text:gsub("^[ \t\r\n\11\12]+", ""):gsub("[ \t\r\n\11\12]+$", ""))
end

local function jsonString(text)
    local escapes = {['\n'] = '\\n', ['\r'] = '\\r', ['\t'] = '\\t'}
    return '"' .. text:gsub('[%z\1-\31\\"]', function(c)
        if c == '"' then return '\\"' end
        if c == '\\' then return '\\\\' end
        if escapes[c] then return escapes[c] end
        return string.format('\\u%04x', string.byte(c))
    end) .. '"'
end

local function encodeRequest(text, mode, context, includeContext)
    text = RP.Trim(text:gsub("\r\n", "\n"):gsub("\r", "\n"))
    if text == "" then return nil, "请先输入原句。" end
    if #text > 2000 then return nil, "原句超过 2000 字节，请缩短。" end
    if text:find("[%z\1-\8\11\12\14-\31]") then return nil, "原句包含不支持的控制字符。" end
    context = mode ~= "normal" and includeContext ~= false and RP.Trim(context or "") or ""
    if #context > 4000 then return nil, "背景超过 4000 字节，请缩短。" end
    if context:find("[%z\1-\8\11\12\14-\31]") then return nil, "背景包含不支持的控制字符。" end
    local body = '"source":' .. jsonString(text) .. ',"context":' .. jsonString(context) .. '}'
    if mode and includeContext ~= nil then
        return RP.gamePrefix .. '{"mode":' .. jsonString(mode) .. ',"include_context":'
            .. (includeContext and "true" or "false") .. ',' .. body
    end
    if mode then return RP.prefix .. '{"mode":' .. jsonString(mode) .. ',' .. body end
    return RP.desktopPrefix .. '{' .. body
end

function RP.Request(text, expressive, context, includeContext)
    return encodeRequest(text, expressive and "expressive" or "normal", context, includeContext)
end

function RP.DesktopRequest(text, context)
    return encodeRequest(text, nil, context)
end

function RP.CheckResult(text, expressive)
    text = RP.Trim(text)
    if text == "" then return nil, "请先粘贴改写结果。" end
    if text:find("WOWRP/", 1, true) then
        return nil, "这还是请求原文。请等待助手完成后再粘贴。"
    end
    if #text > 255 then return nil, "结果超过 255 字节，请缩短；不会自动截断。" end
    if expressive == false and #text > 140 then
        return nil, "正常模式结果超过 140 字节，请重新改写；不会自动截断。"
    end
    if text:find("[%z\1-\31\127]") or text:find("|", 1, true) or text:match("^[/%.]") then
        return nil, "结果包含换行、控制字符、命令或游戏转义标记，请修改。"
    end
    return text
end
