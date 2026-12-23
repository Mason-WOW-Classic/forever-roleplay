"""Offline Lua tests: no game process, inputs, real clipboard or chat sends."""
import unittest
from pathlib import Path

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

ADDON = Path(__file__).resolve().parent.parent / 'addon' / 'ForeverRP'


@unittest.skipIf(LuaRuntime is None, 'Optional developer dependency: lupa with Lua 5.1')
class ChatHandoffTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.rp = self.lua.table()
        for name in ('Core.lua', 'Chat.lua'):
            self.lua.execute((ADDON / name).read_text(encoding='utf-8'), 'ForeverRP', self.rp)
        self.lua.execute('''
            combat = false; grouped = false; raid = false; guild = false; instance = false
            opens = 0; writes = 0; capacity = 255
            LE_PARTY_CATEGORY_HOME = 1; LE_PARTY_CATEGORY_INSTANCE = 2
            function InCombatLockdown() return combat end
            function IsInGroup(category) if category == 2 then return instance end; return grouped end
            function IsInRaid() return raid end
            function IsInGuild() return guild end
            box = {text='', channel='SAY'}
            function box:GetText() return self.text end
            function box:GetChatType() return self.channel end
            function box:GetMaxBytes() return capacity end
            function box:SetText(text)
                writes = writes + 1
                self.text = truncate and string.sub(text,1,10) or text
                if switchChannel then self.channel = 'SAY' end
            end
            function box:SetCursorPosition(position) self.cursor = position end
            local mapping = {['/s ']='SAY', ['/p ']='PARTY', ['/raid ']='RAID',
                             ['/g ']='GUILD', ['/i ']='INSTANCE_CHAT'}
            ChatFrameUtil = {
                ChooseBoxForSend = function() return box end,
                OpenChat = function(prefix)
                    opens = opens + 1; openedPrefix = prefix
                    box.channel = wrongChannel and 'SAY' or mapping[prefix]
                    return box
                end,
            }
            local forbidden = function() error('Must never send chat or simulate input') end
            SendChatMessage = forbidden; RunMacroText = forbidden
            box.SendText = forbidden; box.SendMessage = forbidden
            C_ChatInfo = {SendChatMessage=forbidden}
        ''')
        self.g = self.lua.globals()

    def refused(self, text='Need 1 healer!', channel='SAY', expressive=False):
        result = self.rp.HandoffToChat(text, channel, expressive)
        self.assertIsInstance(result, tuple)
        self.assertIsNone(result[0])
        return result[1]

    def test_say_is_filled_but_never_sent(self):
        self.assertTrue(self.rp.HandoffToChat('Need 1 healer!', 'SAY', False))
        self.assertEqual(self.g.box.text, 'Need 1 healer!')
        self.assertEqual(self.g.box.cursor, 14)
        self.assertEqual(self.g.openedPrefix, '/s ')

    def test_full_255_byte_message_does_not_include_channel_prefix(self):
        text = 'x' * 255
        self.assertTrue(self.rp.HandoffToChat(text, 'SAY', True))
        self.assertEqual(self.g.box.text, text)
        self.assertEqual(self.g.openedPrefix, '/s ')

    def test_channels_require_the_matching_membership(self):
        for channel in ('PARTY', 'RAID', 'GUILD', 'INSTANCE_CHAT'):
            self.refused(channel=channel)
        self.assertEqual(self.g.opens, 0)
        self.g.grouped = self.g.raid = self.g.guild = self.g.instance = True
        for channel in ('PARTY', 'RAID', 'GUILD', 'INSTANCE_CHAT'):
            self.g.box.text = ''
            self.assertTrue(self.rp.HandoffToChat('Hello!', channel, False))
            self.assertEqual(self.g.box.channel, channel)

    def test_combat_or_unreadable_state_never_opens_chat(self):
        for value in (True, None):
            self.g.combat = value
            self.refused()
        self.assertEqual(self.g.opens, 0)
        self.assertEqual(self.g.writes, 0)

    def test_existing_native_draft_is_preserved(self):
        self.g.box.text = 'Unsent whisper draft'
        self.refused()
        self.assertEqual(self.g.box.text, 'Unsent whisper draft')
        self.assertEqual(self.g.opens, 0)

    def test_restricted_native_draft_and_capacity_are_omitted(self):
        self.lua.execute("function issecretvalue(v) return v == 'SECRET' end")
        self.g.box.text = 'SECRET'
        self.refused()
        self.assertEqual(self.g.opens, 0)
        self.g.box.text = ''
        self.g.capacity = 'SECRET'
        self.refused()
        self.assertEqual(self.g.writes, 0)

    def test_wrong_channel_is_not_silently_changed_to_say(self):
        self.g.grouped, self.g.wrongChannel = True, True
        self.refused(channel='PARTY')
        self.assertEqual(self.g.writes, 0)

    def test_small_capacity_or_client_truncation_rejects_instead_of_truncating(self):
        self.g.capacity = 10
        self.refused()
        self.assertEqual(self.g.writes, 0)
        self.g.capacity, self.g.truncate = 255, True
        self.refused()
        self.assertEqual(self.g.box.text, '')

    def test_channel_changes_during_text_insertion_are_rejected(self):
        self.g.grouped, self.g.switchChannel = True, True
        self.refused(channel='PARTY')
        self.assertEqual(self.g.box.text, '')

    def test_restricted_api_errors_remain_local_and_do_not_retry(self):
        self.lua.execute("function ChatFrameUtil.OpenChat() opens=opens+1; error('restricted') end")
        self.refused()
        self.assertEqual(self.g.opens, 1)
        self.assertEqual(self.g.writes, 0)

    def test_missing_api_and_unsupported_channel_fail_before_open(self):
        self.refused(channel='WHISPER')
        self.g.ChatFrameUtil.ChooseBoxForSend = None
        self.refused()
        self.assertEqual(self.g.opens, 0)

    def test_command_request_and_normal_overflow_never_reach_chat(self):
        for text in ('/reload', 'WOWRP/3\nrequest', 'x' * 141, 'bad\nline'):
            self.refused(text=text)
        self.assertEqual(self.g.opens, 0)

    def test_missing_or_redirected_returned_box_does_not_receive_the_result(self):
        self.lua.execute('function ChatFrameUtil.OpenChat() return nil end')
        self.refused()
        self.lua.execute('function ChatFrameUtil.OpenChat() return {} end')
        self.refused()
        self.assertEqual(self.g.writes, 0)

    def test_current_chat_preserves_party_and_does_not_guess_whisper_or_custom_channels(self):
        self.g.grouped = True
        self.g.box.channel = 'PARTY'
        self.assertTrue(self.rp.HandoffToCurrentChat('Need 1 healer!'))
        self.assertEqual(self.g.box.channel, 'PARTY')
        self.assertEqual(self.g.openedPrefix, '/p ')
        self.g.box.text = ''
        for channel in ('WHISPER', 'CHANNEL', None):
            self.g.box.channel = channel
            refused = self.rp.HandoffToCurrentChat('Hello!')
            self.assertIsNone(refused[0])
        self.assertEqual(self.g.opens, 1)

    def test_focus_override_cannot_receive_or_erase_a_draft(self):
        self.g.CHAT_FOCUS_OVERRIDE = self.lua.table()
        self.refused()
        self.assertEqual(self.g.opens, 0)
        self.assertEqual(self.g.writes, 0)


if __name__ == '__main__':
    unittest.main()
