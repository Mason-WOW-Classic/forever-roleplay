"""Optional Lua 5.1 checks with mocked WoW APIs; never starts a game client."""
import unittest
from pathlib import Path

from companion.core import DraftRequest, parse_request

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

ADDON = Path(__file__).resolve().parent.parent / 'addon' / 'ForeverRP'


@unittest.skipIf(LuaRuntime is None, 'Optional developer dependency: lupa with Lua 5.1')
class AddonTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.rp = self.lua.table()
        for name in ('Core.lua', 'RecentTargets.lua', 'Context.lua'):
            self.lua.execute((ADDON / name).read_text(encoding='utf-8'), 'ForeverRP', self.rp)

    def test_lua_to_python_wire_with_quotes_newlines_and_unicode(self):
        source = '开怪，收拾迪菲亚 "hi" \\ 路线'
        context = '地点：死亡矿井\n队友：Player1 - 牧师\nWOWRP/3'
        self.assertEqual(parse_request(self.rp.Request(source, True, context)),
                         DraftRequest(source, 'expressive', context))
        self.assertEqual(parse_request(self.rp.Request(source, False, context)).context, '')

    def test_chinese_utf8_bytes_are_not_control_or_whitespace(self):
        self.assertEqual(self.rp.Trim('  龙侠  '), '龙侠')
        self.assertEqual(self.rp.CheckResult('先杀奶！'), '先杀奶！')
        self.assertEqual(parse_request(self.rp.Request('龙侠', True, '地点：龙侠')).text, '龙侠')
        self.assertIsInstance(self.rp.CheckResult('bad\nline'), tuple)

    def test_party_snapshot_only_contains_available_public_fields(self):
        self.lua.execute('''
            function GetRealZoneText() return '死亡矿井' end
            function GetZoneText() return '死亡矿井' end
            function GetSubZoneText() return '铁甲湾' end
            function UnitExists() return false end
            function UnitIsUnit() return false end
            function UnitName(unit) if unit == 'party1' then return 'Player1' end end
            function UnitClass() return '牧师', 'PRIEST' end
        ''')
        snapshot = self.rp.CaptureContext()
        self.assertEqual(snapshot.count('死亡矿井'), 1)
        self.assertIn('队友：Player1 - 牧师', snapshot)
        self.assertIn('铁甲湾', snapshot)
        self.assertNotIn('治疗', snapshot)

    def test_raid_omits_self_and_restricted_names(self):
        self.lua.execute('''
            function UnitExists(unit) return unit == 'raid1' end
            function UnitIsUnit(unit) return unit == 'raid1' end
            function UnitName(unit)
                if unit == 'raid1' then return 'Self' end
                if unit == 'raid2' then return 'SECRET_NAME' end
                if unit == 'raid3' then return 'Player3' end
            end
            function UnitClass() return '盗贼' end
            function issecretvalue(v) return v == 'SECRET_NAME' end
        ''')
        snapshot = self.rp.CaptureContext()
        self.assertNotIn('Self', snapshot)
        self.assertNotIn('SECRET_NAME', snapshot)
        self.assertIn('Player3 - 盗贼', snapshot)

    def test_unavailable_apis_do_not_invent_values(self):
        self.lua.execute('function GetRealZoneText() error("restricted") end')
        self.assertEqual(self.rp.CaptureContext(), '')

    def test_large_roster_budget_and_partial_notice(self):
        self.lua.execute('''
            function UnitExists() return true end
            function UnitIsUnit() return false end
            function UnitName(unit) return string.rep('名字', 30) .. unit end
            function UnitClass() return '牧师' end
        ''')
        snapshot = self.rp.CaptureContext()
        self.assertLessEqual(len(snapshot.encode('utf-8')), 4000)
        self.assertIn('仅列出部分队友', snapshot)

    def test_compact_ui_macro_copy_focus_editable_preview_and_stale_guards(self):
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
        self.lua.execute((ADDON / 'UI.lua').read_text(encoding='utf-8'), 'ForeverRP', self.rp)
        g = self.lua.globals()
        widgets = list(g.widgets.values())
        source, preview, request = [w for w in widgets if w.kind == 'EditBox']
        mode = next(w for w in widgets if w.kind == 'CheckButton')
        self.assertTrue(mode.GetChecked(mode))
        self.assertEqual([w.text for w in widgets if w.kind == 'Button'], ['改写', '放入聊天框（不发送）'])
        main = next(w for w in widgets if w.frameName == 'ForeverRPFrame')
        popup = next(w for w in widgets if w.frameName == 'ForeverRPCopyFrame')
        g.SlashCmdList.FOREVERRP('')
        self.assertTrue(main.IsShown(main))
        g.SlashCmdList.FOREVERRP('')
        self.assertTrue(main.IsShown(main))  # Repeated macro click opens/focuses, never toggles closed.
        self.rp.CaptureContext = lambda: '地点：西部荒野'
        source.SetText(source, '缺1奶')
        g.click(g.findButton('改写'))
        self.assertTrue(popup.IsShown(popup))
        self.assertEqual(parse_request(request.GetText(request)), DraftRequest('缺1奶', 'expressive', '地点：西部荒野'))
        request.scripts.OnKeyUp(request, 'C')
        self.assertTrue(popup.IsShown(popup))  # An ordinary C cannot claim the request was copied.
        g.ctrl = True
        request.scripts.OnKeyUp(request, 'C')
        self.assertFalse(popup.IsShown(popup))
        self.assertTrue(self.lua.eval('function(a,b) return a == b end')(g.focused, preview))
        preview.SetText(preview, 'Need 1 healer!')  # Simulate the player's paste, not OS input.
        preview.SetText(preview, 'Need 1 healer, please!')
        calls = []
        g.recordHandoff = lambda text: calls.append(text) or True
        self.lua.execute('local _, rp = ...; function rp.HandoffToCurrentChat(text) return recordHandoff(text) end', 'ForeverRP', self.rp)
        g.click(g.findButton('放入聊天框（不发送）'))
        self.assertEqual(calls, ['Need 1 healer, please!'])
        self.assertIsNone(g.focused)
        g.SlashCmdList.FOREVERRP('')
        source.SetText(source, '缺1坦')
        self.assertEqual(preview.GetText(preview), '')
        self.assertEqual(request.GetText(request), '')
        g.click(g.findButton('放入聊天框（不发送）'))
        self.assertEqual(len(calls), 1)
        g.click(g.findButton('改写'))
        request.scripts.OnEscapePressed(request)
        self.assertFalse(popup.IsShown(popup))
        preview.SetText(preview, 'Need 1 tank!')
        g.click(g.findButton('放入聊天框（不发送）'))
        self.assertEqual(len(calls), 1)  # Cancelled preparation cannot hand off an old preview.
        g.click(g.findButton('改写'))
        self.rp.HandleTargetHistoryEvent('ZONE_CHANGED_NEW_AREA')
        self.assertEqual(request.GetText(request), '')
        self.assertEqual(preview.GetText(preview), '')
        mode.SetChecked(mode, False)
        g.click(mode)
        self.assertEqual(preview.GetText(preview), '')
        preview.SetText(preview, 'Old expressive result')
        g.click(g.findButton('放入聊天框（不发送）'))
        self.assertEqual(len(calls), 1)
        def no_context(): raise AssertionError('Game Normal must not capture scene context')
        self.rp.CaptureContext = no_context
        g.click(g.findButton('改写'))
        self.assertEqual(parse_request(request.GetText(request)), DraftRequest('缺1坦', 'normal', ''))
        preview.SetText(preview, 'Need 1 tank!')
        g.click(g.findButton('放入聊天框（不发送）'))
        self.assertEqual(len(calls), 1)  # Preparing alone is not a copy acknowledgment.
        request.scripts.OnKeyUp(request, 'C')
        preview.SetText(preview, 'x' * 141)
        g.click(g.findButton('放入聊天框（不发送）'))
        self.assertEqual(len(calls), 1)  # Normal preview uses the 140-byte budget.
        preview.SetText(preview, 'Need 1 tank!')
        g.click(g.findButton('放入聊天框（不发送）'))
        self.assertEqual(calls[-1], 'Need 1 tank!')
        g.SlashCmdList.FOREVERRP('')
        self.assertFalse(mode.GetChecked(mode))  # Closing/opening preserves the session choice.
        mode.SetChecked(mode, True)
        g.click(mode)
        self.assertEqual(request.GetText(request), '')
        self.assertEqual(preview.GetText(preview), '')
        source.scripts.OnCursorChanged(source, 0, -200, 1, 14)
        self.assertEqual(source.parent.scroll, 164)
        source.scripts.OnCursorChanged(source, 0, -10, 1, 14)
        self.assertEqual(source.parent.scroll, 10)
        g.SlashCmdList.FOREVERRP('status')
        self.assertTrue(any(self.rp.version in w.GetText(w) for w in widgets if w.kind == 'FontString'))

    def test_v4_lua_request_has_no_mode_and_matches_python_transport(self):
        context = '地点：死亡矿井\n队友：Player1 - 牧师'
        wire = self.rp.DesktopRequest('缺1奶', context)
        self.assertEqual(parse_request(wire), DraftRequest('缺1奶', None, context))
        self.assertTrue(wire.startswith('WOWRP/4\nReal DonaldTrump\n'))

    def test_secret_guard_errors_skip_context_and_normal_budget_is_enforced(self):
        self.lua.execute('''
            function GetRealZoneText() return 'Hidden' end
            function issecretvalue() error('cannot inspect') end
        ''')
        self.assertEqual(self.rp.CaptureContext(), '')
        self.assertIsInstance(self.rp.CheckResult('x' * 141, False), tuple)
        self.assertEqual(self.rp.CheckResult('x' * 255, True), 'x' * 255)

    def test_context_skips_markup_controls_and_oversized_public_names(self):
        self.lua.execute('''
            function GetRealZoneText() return 'bad|Kzone' end
            function GetZoneText() return string.rep('x',201) end
            function GetSubZoneText() return 'Westfall' end
            function UnitExists() return false end
            function UnitIsUnit() return false end
            function UnitName(unit) if unit == 'party1' then return 'bad\\nname' end end
        ''')
        self.assertEqual(self.rp.CaptureContext(), '地点：Westfall')

    def test_maximum_valid_draft_and_context_fit_the_clipboard_transport(self):
        source = 'a' + '\n\t\\"' * 499 + 'z'
        context = 'b' + '\n\t\\"' * 999 + 'z'
        wire = self.rp.Request(source, True, context)
        self.assertLessEqual(len(wire.encode('utf-16-le')) + 2, 32768)
        self.assertEqual(parse_request(wire), DraftRequest(source, 'expressive', context))
        desktop = self.rp.DesktopRequest(source, context)
        self.assertLessEqual(len(desktop.encode('utf-16-le')) + 2, 32768)
        self.assertEqual(parse_request(desktop), DraftRequest(source, None, context))
        self.assertIsInstance(self.rp.Request('bad\x01draft', True, ''), tuple)


if __name__ == '__main__': unittest.main()
