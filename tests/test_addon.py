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
        game = self.rp.Request(source, True, context, True)
        self.assertLessEqual(len(game.encode('utf-16-le')) + 2, 32768)
        self.assertEqual(parse_request(game), DraftRequest(source, 'expressive', context))
        desktop = self.rp.DesktopRequest(source, context)
        self.assertLessEqual(len(desktop.encode('utf-16-le')) + 2, 32768)
        self.assertEqual(parse_request(desktop), DraftRequest(source, None, context))
        self.assertIsInstance(self.rp.Request('bad\x01draft', True, ''), tuple)


if __name__ == '__main__': unittest.main()
