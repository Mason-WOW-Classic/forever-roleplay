local _, RP = ...

-- Called only from the player's explicit UI click. Never invokes a send method.
local channels = {
    SAY = {prefix = "/s "},
    PARTY = {prefix = "/p ", available = function() return RP.PublicValue(IsInGroup, LE_PARTY_CATEGORY_HOME) end},
    RAID = {prefix = "/raid ", available = function() return RP.PublicValue(IsInRaid, LE_PARTY_CATEGORY_HOME) end},
    GUILD = {prefix = "/g ", available = function() return RP.PublicValue(IsInGuild) end},
    INSTANCE_CHAT = {prefix = "/i ", available = function() return RP.PublicValue(IsInGroup, LE_PARTY_CATEGORY_INSTANCE) end},
}

function RP.HandoffToChat(text, channel, expressive, expectedBox)
    local valid, err = RP.CheckResult(text, expressive)
    if not valid then return nil, err end
    local choice = channels[channel]
    if not choice then return nil, "请选择支持的频道；密语和自定义频道请手动粘贴。" end
    if type(InCombatLockdown) ~= "function" or RP.PublicValue(InCombatLockdown) ~= false then
        return nil, "战斗中或状态不可读：请在原生聊天框手动选择频道、Ctrl+V。"
    end
    if choice.available and choice.available() ~= true then
        return nil, "当前不在所选频道对应的队伍、团队或公会中；请手动选择频道。"
    end
    local util = ChatFrameUtil
    if type(util) ~= "table" or type(util.OpenChat) ~= "function"
        or type(util.ChooseBoxForSend) ~= "function" then
        return nil, "当前客户端聊天接口不可用，请在原生聊天框手动 Ctrl+V。"
    end
    local previous = RP.PublicValue(util.ChooseBoxForSend)
    if CHAT_FOCUS_OVERRIDE ~= nil or (expectedBox and previous ~= expectedBox) then
        return nil, "原生聊天框被其他界面接管或已变化，请手动选择频道、粘贴。"
    end
    if not previous or RP.PublicValue(previous.GetText, previous) ~= "" then
        return nil, "原生聊天框已有草稿或内容不可读，未覆盖；请先手动处理该草稿。"
    end
    local editBox
    local ok, reason = pcall(function()
        -- Open the channel separately so its slash prefix cannot consume the
        -- message's byte budget. OpenChat parses a channel, but does not send.
        editBox = util.OpenChat(choice.prefix)
        if not editBox or editBox ~= previous then return "无法确认原生聊天框，请手动选择频道、粘贴。" end
        if RP.PublicValue(editBox.GetChatType, editBox) ~= channel then
            return "客户端没有选中要求的频道，请手动选择频道、粘贴。"
        end
        local maxBytes = RP.PublicValue(editBox.GetMaxBytes, editBox)
        if type(maxBytes) ~= "number" or (maxBytes > 0 and #valid > maxBytes) then
            return "结果超过客户端聊天框容量或容量不可读，未填入；请缩短后重试。"
        end
        editBox:SetText(valid)
        if RP.PublicValue(editBox.GetText, editBox) ~= valid
            or RP.PublicValue(editBox.GetChatType, editBox) ~= channel then
            pcall(editBox.SetText, editBox, "")
            return "客户端改变了结果或频道，已取消填入；请手动粘贴并核对。"
        end
        editBox:SetCursorPosition(#valid)
    end)
    if not ok then
        if editBox and editBox == previous then pcall(editBox.SetText, editBox, "") end
        return nil, "客户端限制了填入操作，请在原生聊天框手动粘贴。"
    end
    if reason then return nil, reason end
    return true
end

function RP.HandoffToCurrentChat(text)
    local util = ChatFrameUtil
    if type(util) ~= "table" or type(util.ChooseBoxForSend) ~= "function" then
        return nil, "当前客户端聊天接口不可用，请在原生聊天框手动粘贴。"
    end
    local box = RP.PublicValue(util.ChooseBoxForSend)
    local channel = box and RP.PublicValue(box.GetChatType, box)
    if not channels[channel] then
        return nil, "密语、自定义或不可读频道请在原生聊天框手动粘贴；不会自动改为说。"
    end
    return RP.HandoffToChat(text, channel, nil, box)
end
