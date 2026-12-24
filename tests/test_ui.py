"""Mock UI checks. Native Ctrl+C event ordering still needs player verification."""
import unittest

from companion.core import DraftRequest, parse_request
from test_addon import ADDON, LuaRuntime


@unittest.skipIf(LuaRuntime is None, 'Optional developer dependency: lupa with Lua 5.1')
class ShortcutUITests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.rp = self.lua.table()
        for name in ('Core.lua', 'RecentTargets.lua', 'Context.lua'):
            self.lua.execute((ADDON/name).read_text(encoding='utf-8'), 'ForeverRP', self.rp)
        self.lua.execute('''
            widgets = {}; UIParent = {}; UISpecialFrames = {}; SlashCmdList = {}; ctrl = false
            local methods = {}
            function methods:SetScript(event, fn) self.scripts[event] = fn end
            function methods:SetText(value)
                self.text = value
                if self.scripts.OnTextChanged then self.scripts.OnTextChanged(self) end
            end
            function methods:GetText() return rawget(self, 'text') or '' end
            function methods:SetChecked(value) self.checked = value end
            function methods:GetChecked() return rawget(self, 'checked') or false end
            function methods:IsShown() return rawget(self, 'shown') or false end
            function methods:Show() self.shown = true end
            function methods:Hide()
                local wasShown = self:IsShown()
                self.shown = false
                if wasShown and self.scripts.OnHide then self.scripts.OnHide(self) end
            end
            function methods:SetFocus() focused = self end
            function methods:ClearFocus() if focused == self then focused = nil end end
            function methods:GetHeight() return 50 end
            function methods:GetVerticalScroll() return rawget(self, 'scroll') or 0 end
            function methods:GetVerticalScrollRange() return 300 end
            function methods:SetVerticalScroll(value) self.scroll = value end
            local newWidget
            function methods:CreateFontString() return newWidget('FontString') end
            newWidget = function(kind)
                local widget = {kind=kind, scripts={}}
                setmetatable(widget, {__index=function(_, key) return methods[key] or function() end end})
                widgets[#widgets+1] = widget
                return widget
            end
            function CreateFrame(kind, name, parent)
                local widget = newWidget(kind)
                widget.parent = parent; widget.frameName = name
                widget.TitleText = newWidget('FontString')
                return widget
            end
            function IsControlKeyDown() return ctrl end
            function GetBuildInfo() return '1.60.1','71542','test',16001 end
            function SendChatMessage() error('Must never send') end
            function CopyToClipboard() error('Must require the player to press Ctrl+C') end
            function RunMacroText() error('Must never simulate game commands') end
            function findButton(text)
                for _, w in ipairs(widgets) do
                    if w.kind == 'Button' and w.text == text then return w end
                end
            end
            function click(button) button.scripts.OnClick(button) end
        ''')
        self.lua.execute('''
            timers = {}
            C_Timer = {After=function(delay, fn) timers[#timers+1] = fn end}
            function runTimers()
                local waiting = timers; timers = {}
                for _, fn in ipairs(waiting) do fn() end
            end
        ''')
        self.lua.execute((ADDON/'UI.lua').read_text(encoding='utf-8'), 'ForeverRP', self.rp)
        self.g = self.lua.globals()
        self.widgets = list(self.g.widgets.values())
        self.source, self.preview = [w for w in self.widgets if w.kind == 'EditBox']
        self.mode = next(w for w in self.widgets if w.kind == 'CheckButton')
        self.main = next(w for w in self.widgets if w.frameName == 'ForeverRPFrame')
        self.calls = []
        self.g.recordHandoff = lambda text: self.calls.append(text) or True
        self.lua.execute('local _,rp=...; function rp.HandoffToCurrentChat(text) return recordHandoff(text) end',
                         'ForeverRP', self.rp)
        self.rp.CaptureContext = lambda: '地点：西部荒野'
        self.g.SlashCmdList.FOREVERRP('')

    def begin(self, text='缺1奶'):
        self.source.SetText(self.source, text)
        self.g.ctrl = True
        self.source.scripts.OnKeyDown(self.source, 'C')
        # This inspects the staged value. It does not emulate native OS copy order.
        return self.source.GetText(self.source)

    def finish(self):
        self.g.ctrl = False  # Ctrl can be released before C; an existing stage still completes.
        self.source.scripts.OnKeyUp(self.source, 'C')
        self.g.runTimers()

    def handoff(self):
        self.g.click(self.g.findButton('放入聊天框（不发送）'))

    def test_default_mode_and_panel_have_no_rewrite_button_or_popup(self):
        self.assertTrue(self.mode.GetChecked(self.mode))
        self.assertEqual([w.text for w in self.widgets if w.kind == 'Button'], ['放入聊天框（不发送）'])
        self.assertFalse(any(w.frameName == 'ForeverRPCopyFrame' for w in self.widgets))
        self.g.SlashCmdList.FOREVERRP('')
        self.assertTrue(self.main.IsShown(self.main))
        self.g.SlashCmdList.FOREVERRP('status')
        self.assertTrue(any(self.rp.version in w.GetText(w) for w in self.widgets if w.kind == 'FontString'))

    def test_ctrl_c_stages_full_request_then_restores_source_and_allows_manual_preview(self):
        original = '缺1奶 "原文"\n别开怪'
        wire = self.begin(original)
        self.assertEqual(parse_request(wire), DraftRequest(original, 'expressive', '地点：西部荒野'))
        self.preview.SetText(self.preview, 'Need 1 healer!')
        self.handoff()
        self.assertEqual(self.calls, [])  # Key-down alone is not a copy acknowledgment.
        self.finish()
        self.assertEqual(self.source.GetText(self.source), original)
        self.assertTrue(self.lua.eval('function(a,b) return a==b end')(self.g.focused, self.preview))
        self.preview.SetText(self.preview, 'Need 1 healer, please!')
        self.handoff()
        self.assertEqual(self.calls, ['Need 1 healer, please!'])
        self.assertIsNone(self.g.focused)

    def test_mode_change_restores_staged_draft_and_invalidates_handoff(self):
        self.begin()
        self.source.scripts.OnKeyUp(self.source, 'C')
        self.mode.SetChecked(self.mode, False)
        self.g.click(self.mode)
        self.g.runTimers()
        self.assertEqual(self.source.GetText(self.source), '缺1奶')
        self.assertEqual(self.preview.GetText(self.preview), '')
        self.preview.SetText(self.preview, 'Old expressive result')
        self.handoff()
        self.assertEqual(self.calls, [])
        self.g.SlashCmdList.FOREVERRP('')
        self.assertFalse(self.mode.GetChecked(self.mode))

    def test_source_edit_cancels_delayed_restore_without_losing_new_text(self):
        self.begin()
        self.source.scripts.OnKeyUp(self.source, 'C')
        self.source.SetText(self.source, '新的原文')
        self.g.runTimers()
        self.assertEqual(self.source.GetText(self.source), '新的原文')
        self.assertEqual(self.preview.GetText(self.preview), '')
        self.handoff()
        self.assertEqual(self.calls, [])

    def test_zone_change_and_hide_cancel_delayed_focus_transfer(self):
        for action in ('zone', 'hide'):
            with self.subTest(action=action):
                self.g.SlashCmdList.FOREVERRP('')
                self.begin()
                self.source.scripts.OnKeyUp(self.source, 'C')
                if action == 'zone':
                    self.rp.HandleTargetHistoryEvent('ZONE_CHANGED_NEW_AREA')
                else:
                    self.main.Hide(self.main)
                self.g.runTimers()
                self.assertEqual(self.source.GetText(self.source), '缺1奶')
                self.assertEqual(self.preview.GetText(self.preview), '')
                self.assertFalse(self.lua.eval('function(a,b) return a==b end')(self.g.focused, self.preview))
                self.handoff()
                self.assertEqual(self.calls, [])

    def test_normal_does_not_capture_context_and_uses_140_byte_preview(self):
        self.mode.SetChecked(self.mode, False)
        self.g.click(self.mode)
        def forbidden(): raise AssertionError('Normal must not capture scene')
        self.rp.CaptureContext = forbidden
        self.assertEqual(parse_request(self.begin()), DraftRequest('缺1奶', 'normal', ''))
        self.finish()
        self.preview.SetText(self.preview, 'x'*141)
        self.handoff()
        self.assertEqual(self.calls, [])
        self.preview.SetText(self.preview, 'x'*140)
        self.handoff()
        self.assertEqual(self.calls, ['x'*140])

    def test_other_keys_and_invalid_sources_do_not_stage_a_request(self):
        self.source.SetText(self.source, 'draft')
        self.g.ctrl = False
        self.source.scripts.OnKeyDown(self.source, 'C')
        self.assertEqual(self.source.GetText(self.source), 'draft')
        self.g.ctrl = True
        for key in ('A','V','X','LCTRL','RCTRL'):
            self.source.scripts.OnKeyDown(self.source, key)
            self.assertEqual(self.source.GetText(self.source), 'draft')
        for draft in ('', 'x'*2001):
            self.source.SetText(self.source, draft)
            self.source.scripts.OnKeyDown(self.source, 'C')
            self.source.scripts.OnKeyUp(self.source, 'C')
            self.g.runTimers()
            self.assertEqual(self.source.GetText(self.source), draft)
            self.handoff()
            self.assertEqual(self.calls, [])
        self.source.scripts.OnCursorChanged(self.source, 0, -200, 1, 14)
        self.assertEqual(self.source.parent.scroll, 164)

    def test_escape_enter_and_repeated_key_down_preserve_original(self):
        for event in ('OnEscapePressed', 'OnEnterPressed'):
            with self.subTest(event=event):
                self.g.SlashCmdList.FOREVERRP('')
                wire = self.begin()
                self.source.scripts.OnKeyDown(self.source, 'C')
                self.assertEqual(self.source.GetText(self.source), wire)
                self.source.scripts.OnKeyUp(self.source, 'C')
                self.source.scripts[event](self.source)
                self.g.runTimers()
                self.assertEqual(self.source.GetText(self.source), '缺1奶')
                self.assertIsNone(self.g.focused)
                self.handoff()
                self.assertEqual(self.calls, [])


if __name__ == '__main__':
    unittest.main()
