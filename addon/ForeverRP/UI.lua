local _, RP = ...
local frame = CreateFrame("Frame", "ForeverRPFrame", UIParent, "BasicFrameTemplateWithInset")
frame:SetSize(560, 465)
frame:SetPoint("CENTER")
frame:SetMovable(true)
frame:EnableMouse(true)
frame:RegisterForDrag("LeftButton")
frame:SetScript("OnDragStart", frame.StartMoving)
frame:SetScript("OnDragStop", frame.StopMovingOrSizing)
frame:SetClampedToScreen(true)
frame:SetFrameStrata("DIALOG")
frame.TitleText:SetText("ForeverRP — Real DonaldTrump")
frame:Hide()
table.insert(UISpecialFrames, "ForeverRPFrame")

local function label(text, y)
    local fs = frame:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    fs:SetPoint("TOPLEFT", 20, y)
    fs:SetWidth(520)
    fs:SetJustifyH("LEFT")
    fs:SetText(text)
    return fs
end

local function edit(y, height, parent)
    local background = CreateFrame("Frame", nil, parent or frame, "BackdropTemplate")
    background:SetPoint("TOPLEFT", 20, y)
    background:SetSize(520, height)
    background:SetBackdrop({bgFile = "Interface\\Buttons\\WHITE8X8"})
    background:SetBackdropColor(0, 0, 0, 0.45)
    local scroll = CreateFrame("ScrollFrame", nil, background)
    scroll:SetPoint("TOPLEFT", 5, -3)
    scroll:SetPoint("BOTTOMRIGHT", -25, 3)
    local box = CreateFrame("EditBox", nil, scroll)
    box:SetSize(480, height - 6)
    box:SetMultiLine(true)
    box:SetAutoFocus(false)
    box:SetFontObject(ChatFontNormal)
    box:SetMaxLetters(0)
    box:SetMaxBytes(0)
    box:SetTextInsets(5, 5, 6, 6)
    box:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)
    -- Enter never sends: it only clears this draft box's focus.
    box:SetScript("OnEnterPressed", function(self) self:ClearFocus() end)
    scroll:SetScrollChild(box)
    -- Use native primitives rather than a legacy scroll-frame template.
    local slider = CreateFrame("Slider", nil, background)
    slider:SetPoint("TOPRIGHT", -3, -4)
    slider:SetPoint("BOTTOMRIGHT", -3, 4)
    slider:SetWidth(14)
    slider:SetOrientation("VERTICAL")
    slider:SetMinMaxValues(0, 1)
    slider:SetValueStep(1)
    slider:SetThumbTexture("Interface\\Buttons\\UI-ScrollBar-Knob")
    local thumb = slider:GetThumbTexture()
    if thumb then thumb:SetSize(14, 24) end
    slider:SetValue(0)
    slider:SetScript("OnValueChanged", function(_, value) scroll:SetVerticalScroll(value) end)
    scroll:SetScript("OnVerticalScroll", function(_, value)
        if slider:GetValue() ~= value then slider:SetValue(value) end
    end)
    scroll:SetScript("OnScrollRangeChanged", function(_, _, range)
        slider:SetMinMaxValues(0, math.max(1, range))
        slider:SetEnabled(range > 0)
        if scroll:GetVerticalScroll() > range then scroll:SetVerticalScroll(range) end
    end)
    local function wheel(_, delta)
        scroll:SetVerticalScroll(math.max(0, math.min(scroll:GetVerticalScroll() - delta * 30,
            scroll:GetVerticalScrollRange())))
    end
    scroll:EnableMouseWheel(true)
    scroll:SetScript("OnMouseWheel", wheel)
    box:EnableMouseWheel(true)
    box:SetScript("OnMouseWheel", wheel)
    box:SetScript("OnCursorChanged", function(_, _, cursorY, _, cursorHeight)
        scroll:UpdateScrollChildRect()
        local top, visible = scroll:GetVerticalScroll(), scroll:GetHeight()
        local cursor = -cursorY
        local desired = top
        if cursor < top then desired = cursor
        elseif cursor + cursorHeight > top + visible then desired = cursor + cursorHeight - visible end
        scroll:SetVerticalScroll(math.max(0, math.min(desired, scroll:GetVerticalScrollRange())))
    end)
    return box
end

local function button(text, x, y, width, callback)
    local b = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
    b:SetPoint("TOPLEFT", x, y)
    b:SetSize(width, 26)
    b:SetText(text)
    b:SetScript("OnClick", callback)
    return b
end

label("原文（Ctrl+C 开始改写）", -42)
local expressive = true
local includeEnvironment = true
local mode = CreateFrame("CheckButton", "ForeverRPExpressive", frame, "UICheckButtonTemplate")
mode:SetSize(24, 24)
mode:SetPoint("TOPLEFT", 260, -34)
mode:SetChecked(true)
local modeLabel = mode:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
modeLabel:SetPoint("LEFT", mode, "RIGHT", 2, 0)
modeLabel:SetText("发挥模式")
local environment = CreateFrame("CheckButton", "ForeverRPIncludeContext", frame, "UICheckButtonTemplate")
environment:SetSize(24, 24)
environment:SetPoint("TOPLEFT", 370, -34)
environment:SetChecked(true)
local environmentLabel = environment:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
environmentLabel:SetPoint("LEFT", environment, "RIGHT", 2, 0)
environmentLabel:SetText("引用环境数据")
local source = edit(-66, 90)
label("预览（听到叮声后 Ctrl+V，可编辑）", -212)
local preview = edit(-236, 100)
local status = label("默认发挥并引用环境；两个开关可独立切换。模型设置在 Windows。", -415)
status:SetTextColor(0.45, 0.85, 1)

-- Stage the marked request in this same edit box for the player's native
-- Ctrl+C. Never call CopyToClipboard or synthesize input. Native copy timing
-- must still be checked manually in the released client.
local preparedSource, preparedExpressive, preparedEnvironment
local copied = false
local stage
local internalChange = false

local function setSource(text)
    internalChange = true
    source:SetText(text)
    internalChange = false
end

local function restoreStage()
    local current = stage
    stage = nil
    if current and source:GetText() == current.wire then
        setSource(current.original)
    end
end

local function invalidate()
    restoreStage()
    preparedSource = nil
    preparedExpressive = nil
    preparedEnvironment = nil
    copied = false
    preview:SetText("")
end

mode:SetScript("OnClick", function(self)
    expressive = self:GetChecked() == true
    invalidate()
    status:SetText((expressive and "已开启发挥模式。" or "已切换正常模式。")
        .. "请在原文框重新按 Ctrl+C；不要粘贴旧结果。")
end)
environment:SetScript("OnClick", function(self)
    includeEnvironment = self:GetChecked() == true
    invalidate()
    status:SetText((includeEnvironment and "已开启引用环境数据。" or "已关闭引用环境数据，不附带环境背景。")
        .. "请在原文框重新按 Ctrl+C。")
end)
source:SetScript("OnTextChanged", function()
    if internalChange then return end
    -- Never turn an edited transport envelope into the next user's draft.
    if stage and source:GetText():find("WOWRP/", 1, true) == 1 then
        setSource(stage.original)
    end
    invalidate()
    status:SetText((expressive and "发挥模式：" or "正常模式：") .. "输入完成后直接 Ctrl+C 开始改写。")
end)
source:SetScript("OnKeyDown", function(self, key)
    if (key ~= "C" and key ~= "c") or RP.PublicValue(IsControlKeyDown) ~= true then return end
    if stage then return end -- Do not restage a held/repeated C key.
    local original = self:GetText()
    RP.RefreshTargetZone(false)
    local context = expressive and includeEnvironment and (RP.CaptureContext() or "") or ""
    local wire, err = RP.Request(original, expressive, context, includeEnvironment)
    if not wire then status:SetText(err); return end
    invalidate()
    preparedSource = RP.Trim(original)
    preparedExpressive = expressive
    preparedEnvironment = includeEnvironment
    stage = {original = original, wire = wire}
    setSource(wire)
    self:HighlightText()
    status:SetText("Ctrl+C 请求已准备；松开按键后等待专用叮声，再 Ctrl+V 预览。")
end)
source:SetScript("OnKeyUp", function(_, key)
    if (key ~= "C" and key ~= "c") or not stage then return end
    local current = stage
    local function finishCopy()
        if stage ~= current then return end
        restoreStage()
        if not preparedSource or preparedExpressive ~= expressive or preparedEnvironment ~= includeEnvironment
            or RP.Trim(source:GetText()) ~= preparedSource then
            invalidate()
            return
        end
        copied = true -- Player acknowledgment, not proof of OS clipboard data.
        source:ClearFocus()
        preview:SetFocus()
        preview:HighlightText()
        status:SetText("等待 Windows 助手的专用叮声；完成后 Ctrl+V 预览。无响应请检查助手状态。")
    end
    -- Let the native copy finish before restoring the source/focusing Preview.
    if C_Timer and type(C_Timer.After) == "function" then
        C_Timer.After(0.1, finishCopy)
    else
        finishCopy()
    end
end)
source:SetScript("OnEscapePressed", function(self)
    if stage then invalidate() end
    self:ClearFocus()
end)
source:SetScript("OnEnterPressed", function(self)
    if stage then invalidate() end
    self:ClearFocus()
end)
preview:SetScript("OnTextChanged", function()
    local value = preview:GetText()
    if value == "" then return end
    local text, err = RP.CheckResult(value, expressive)
    local budget = expressive and 255 or 140
    status:SetText(text and ("预览 " .. #text .. "/" .. budget .. " 字节，可编辑；核对后放入聊天框。") or err)
end)
label("原文框直接 Ctrl+C 改写 → 等专用叮声 → 下方 Ctrl+V。", -174)

button("放入聊天框（不发送）", 20, -350, 225, function()
    if not copied or not preparedSource or preparedExpressive ~= expressive or preparedEnvironment ~= includeEnvironment
        or RP.Trim(source:GetText()) ~= preparedSource then
        status:SetText("请先在原文框 Ctrl+C，再粘贴对应的改写结果。")
        return
    end
    local text, err = RP.CheckResult(preview:GetText(), expressive)
    if not text then status:SetText(err); return end
    if type(RP.HandoffToCurrentChat) ~= "function" then
        status:SetText("请手动重启游戏以加载全部插件文件，也可在原生聊天框手动粘贴。")
        return
    end
    local ok, problem = RP.HandoffToCurrentChat(text)
    if ok then frame:Hide() else status:SetText(problem) end
end)
label("保留当前原生频道；请核对频道和文字，再自己按回车发送。", -382)

RP.OnTargetHistoryReset = function()
    invalidate()
    status:SetText("已换主区域，请在原文框重新 Ctrl+C；不要粘贴旧结果。")
end
RP.StartTargetTracking()
frame:SetScript("OnHide", function()
    if stage then invalidate() end
    source:ClearFocus()
    preview:ClearFocus()
end)

SLASH_FOREVERRP1 = "/rp"
SLASH_FOREVERRP2 = "/foreverrp"
SlashCmdList.FOREVERRP = function(command)
    command = RP.Trim(command or ""):lower()
    if command == "close" then frame:Hide(); return end
    frame:Show()
    if command == "status" then
        local version, build, _, interface = GetBuildInfo()
        status:SetText("ForeverRP " .. RP.version .. " | WoW " .. version .. " (" .. build
            .. ") | Interface " .. interface .. " | " .. (expressive and "发挥模式" or "正常模式")
            .. " | " .. (includeEnvironment and "引用环境" or "不引用环境"))
    else
        source:SetFocus()
    end
end
-- No send calls, networking, external clipboard reads or simulated keys.
