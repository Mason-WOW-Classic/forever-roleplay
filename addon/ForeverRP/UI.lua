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

label("原文", -42)
local expressive = true
local mode = CreateFrame("CheckButton", "ForeverRPExpressive", frame, "UICheckButtonTemplate")
mode:SetSize(24, 24)
mode:SetPoint("TOPLEFT", 390, -34)
mode:SetChecked(true)
local modeLabel = mode:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
modeLabel:SetPoint("LEFT", mode, "RIGHT", 2, 0)
modeLabel:SetText("发挥模式")
local source = edit(-66, 90)
label("预览（听到叮声后 Ctrl+V，可编辑）", -212)
local preview = edit(-236, 100)
local status = label("默认发挥；取消上方勾选为正常。模型和背景补充在 Windows 设置。", -415)
status:SetTextColor(0.45, 0.85, 1)

local copyFrame = CreateFrame("Frame", "ForeverRPCopyFrame", frame, "BasicFrameTemplateWithInset")
copyFrame:SetSize(560, 180)
copyFrame:SetPoint("CENTER", frame, "CENTER")
copyFrame:SetFrameStrata("FULLSCREEN_DIALOG")
copyFrame:EnableMouse(true)
copyFrame.TitleText:SetText("按 Ctrl+C 开始改写")
copyFrame:Hide()
local copyHint = copyFrame:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
copyHint:SetPoint("TOPLEFT", 20, -36)
copyHint:SetText("请求已全选。Ctrl+C 后等叮声，再在预览框 Ctrl+V。")
local request = edit(-60, 80, copyFrame)
local preparedSource, preparedExpressive
local copied = false

local function invalidate()
    preparedSource = nil
    preparedExpressive = nil
    copyFrame:Hide()
    request:SetText("")
    preview:SetText("")
end
mode:SetScript("OnClick", function(self)
    expressive = self:GetChecked() == true
    invalidate()
    status:SetText((expressive and "已开启发挥模式。" or "已切换正常模式。")
        .. "请重新改写并复制；不要粘贴旧结果。")
end)
source:SetScript("OnTextChanged", function()
    invalidate()
    status:SetText((expressive and "发挥模式：" or "正常模式：") .. "输入完成后点改写，再 Ctrl+C。")
end)
copyFrame:SetScript("OnHide", function()
    request:ClearFocus()
    if not copied then
        preparedSource = nil
        preparedExpressive = nil
        status:SetText("复制已取消。请重新点击改写。")
    end
end)
request:SetScript("OnEscapePressed", function() copyFrame:Hide() end)
request:SetScript("OnKeyUp", function(_, key)
    if (key == "C" or key == "c") and RP.PublicValue(IsControlKeyDown) == true then
        copied = true
        copyFrame:Hide()
        preview:SetFocus()
        preview:HighlightText()
        status:SetText("等待 Windows 助手的叮声；完成后按 Ctrl+V 预览。")
    end
end)
preview:SetScript("OnTextChanged", function()
    local value = preview:GetText()
    if value == "" then return end
    local text, err = RP.CheckResult(value, expressive)
    local budget = expressive and 255 or 140
    status:SetText(text and ("预览 " .. #text .. "/" .. budget .. " 字节，可编辑；核对后放入聊天框。") or err)
end)

button("改写", 20, -166, 110, function()
    RP.RefreshTargetZone(false)
    local context = expressive and (RP.CaptureContext() or "") or ""
    local wire, err = RP.Request(source:GetText(), expressive, context)
    if not wire then status:SetText(err); return end
    preparedSource = RP.Trim(source:GetText())
    preparedExpressive = expressive
    preview:SetText("")
    copied = false
    request:SetText(wire)
    source:ClearFocus()
    preview:ClearFocus()
    copyFrame:Show()
    request:SetFocus()
    request:HighlightText()
    status:SetText("请 Ctrl+C；模型完成后会自动更新剪贴板并发出叮声。")
end)
button("放入聊天框（不发送）", 20, -350, 225, function()
    if not copied or not preparedSource or preparedExpressive ~= expressive
        or RP.Trim(source:GetText()) ~= preparedSource then
        status:SetText("请先改写、复制请求并粘贴对应的结果。")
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
    status:SetText("已换主区域，请重新改写并复制；不要粘贴旧结果。")
end
RP.StartTargetTracking()
frame:SetScript("OnHide", function()
    copyFrame:Hide()
    source:ClearFocus()
    preview:ClearFocus()
    request:ClearFocus()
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
            .. ") | Interface " .. interface .. " | " .. (expressive and "发挥模式" or "正常模式"))
    else
        source:SetFocus()
    end
end
-- No send calls, networking, external clipboard reads or simulated keys.
