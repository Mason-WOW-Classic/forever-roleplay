"""UI coordinator tests using fakes: never touches the real desktop/clipboard."""
import queue
import tempfile
import unittest
from concurrent.futures import Future
from pathlib import Path
from unittest.mock import patch

from companion.app import App
from companion.clipboard import ClipboardBusy
from companion.core import ClipboardFlow, Config, Rewrite, RewriteError, make_request, make_desktop_request, make_game_request


class Value:
    def __init__(self): self.value = ""
    def set(self, text): self.value = text
    def get(self, *args): return self.value
    def edit_modified(self, value=None):
        if value is not None: self.modified = value
        return getattr(self, 'modified', False)
    def focus_set(self): pass
    def tag_add(self, *args): pass
    def configure(self, **kwargs): pass
    def delete(self, *args): self.value = ""
    def insert(self, index, text): self.value = text


class Root:
    def __init__(self): self.bells = 0
    def bell(self): self.bells += 1
    def after(self, *args): pass


class Clipboard:
    def __init__(self): self.seq, self.text = 1, ""
    def sequence(self): return self.seq
    def snapshot(self): return self.seq, self.text
    def copy(self, text): self.seq += 1; self.text = text
    def replace_if_unchanged(self, seq, expected, text):
        if self.seq != seq or self.text != expected: return None
        self.copy(text)
        return self.seq


class Pool:
    def __init__(self): self.calls = []
    def submit(self, fn, *args):
        future = Future()
        future.set_running_or_notify_cancel()
        self.calls.append((args, future))
        return future


class FlowTests(unittest.TestCase):
    def setUp(self):
        app = object.__new__(App)
        app.closed, app.future = False, None
        app.flow, app.pool, app.events = ClipboardFlow(), Pool(), queue.Queue()
        app.clipboard, app.root = Clipboard(), Root()
        app.notify_complete = app.root.bell  # Fake completion cue; never plays sound.
        app.last_sequence = app.clipboard.sequence()
        app.config, app.key = Config(), ""
        app.result, app.status = Value(), Value()
        app.request, app.pasted, app.expressive = Value(), Value(), Value()
        app.context, app.source = Value(), Value()
        app.include_game_context = Value()
        app.include_game_context.set(True)
        self.app = app

    def copy_request(self, source="先杀奶"):
        self.app.clipboard.copy(make_request(source))
        self.app.poll()
        return self.app.pool.calls[-1][1]

    def test_end_to_end_request_completion_no_loop(self):
        future = self.copy_request()
        future.set_result(Rewrite("normal", "Healer FIRST!"))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, "Healer FIRST!")
        self.assertEqual(self.app.root.bells, 1)
        self.app.poll()
        self.assertEqual(len(self.app.pool.calls), 1)

    def test_unrelated_copy_before_completion_preserved(self):
        future = self.copy_request()
        self.app.clipboard.copy("new unrelated clipboard")
        future.set_result(Rewrite("normal", "Healer FIRST!"))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, "new unrelated clipboard")
        self.assertEqual(self.app.root.bells, 0)

    def test_out_of_order_results_only_latest_wins(self):
        first = self.copy_request()
        second = self.copy_request("不要打羊")
        second.set_result(Rewrite("normal", "Do NOT hit sheep!"))
        first.set_result(Rewrite("normal", "Healer FIRST!"))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, "Do NOT hit sheep!")

    def test_pause_while_running_never_writes(self):
        future = self.copy_request()
        original = self.app.clipboard.text
        self.app.pause()
        future.set_result(Rewrite("normal", "Healer FIRST!"))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, original)

    def test_provider_failure_restores_plain_original_instead_of_request_json(self):
        future = self.copy_request()
        original = self.app.clipboard.text
        future.set_exception(RewriteError("test provider error"))
        self.app.poll()
        self.assertNotEqual(self.app.clipboard.text, original)
        self.assertEqual(self.app.clipboard.text, '先杀奶')
        self.assertIn("test provider error", self.app.status.value)
        self.assertIn('未改写', self.app.status.value)
        sequence = self.app.last_sequence
        self.app.poll()
        self.assertEqual(self.app.last_sequence, sequence)
        self.assertEqual(len(self.app.pool.calls), 1)

    def test_failed_request_never_overwrites_a_newer_copy_even_during_final_restore(self):
        future = self.copy_request()
        future.set_exception(RewriteError('Empty result'))
        original_replace = self.app.clipboard.replace_if_unchanged
        def raced(seq, expected, text):
            self.app.clipboard.copy('new clipboard content')
            return original_replace(seq, expected, text)
        self.app.clipboard.replace_if_unchanged = raced
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, 'new clipboard content')
        self.assertIn('剪贴板未改动', self.app.status.value)

    def test_empty_model_result_restores_original_and_only_emits_error_signal(self):
        self.app.clipboard.copy(make_request('圣诞快乐！', 'expressive'))
        self.app.poll()
        def unexpected_success(): raise AssertionError('Failure must never play completion ding')
        self.app.notify_complete = unexpected_success
        self.app.pool.calls[-1][1].set_exception(RewriteError('模型返回了空文本'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, '圣诞快乐！')
        self.assertIn('改写失败', self.app.status.value)
        self.assertEqual(self.app.root.bells, 1)

    def test_failure_to_restore_clipboard_keeps_polling_and_reports_model_error(self):
        future = self.copy_request()
        original = self.app.clipboard.text
        future.set_exception(RewriteError('Empty result'))
        def busy(*args): raise ClipboardBusy('busy')
        self.app.clipboard.replace_if_unchanged = busy
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, original)
        self.assertIn('Empty result', self.app.status.value)
        self.assertIn('剪贴板未改动', self.app.status.value)

    def test_atomic_final_check_prevents_last_moment_overwrite(self):
        future = self.copy_request()
        future.set_result(Rewrite("normal", "Healer FIRST!"))
        original_replace = self.app.clipboard.replace_if_unchanged
        def raced(seq, expected, text):
            self.app.clipboard.copy("copied during completion")
            return original_replace(seq, expected, text)
        self.app.clipboard.replace_if_unchanged = raced
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, "copied during completion")

    def test_busy_read_retries_without_losing_sequence(self):
        self.app.clipboard.copy(make_request("先杀奶"))
        snapshot = self.app.clipboard.snapshot
        def busy(): raise ClipboardBusy("busy")
        self.app.clipboard.snapshot = busy
        self.app.poll()
        self.assertEqual(self.app.last_sequence, 1)
        self.app.clipboard.snapshot = snapshot
        self.app.poll()
        self.assertEqual(len(self.app.pool.calls), 1)

    def test_checkbox_change_invalidates_inflight_result(self):
        future = self.copy_request()
        original = self.app.clipboard.text
        self.app.expressive.set(True)
        self.app.style_changed()
        future.set_result(Rewrite("normal", "Healer FIRST!"))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, original)

    def test_clipboard_mode_reaches_worker_unchanged(self):
        self.app.clipboard.copy(make_request("先杀奶", "expressive"))
        self.app.poll()
        self.assertEqual(self.app.pool.calls[0][0][3], "expressive")

    def test_context_reaches_worker_with_source(self):
        context = '地点：死亡矿井\n队友：Player1 - 牧师'
        self.app.clipboard.copy(make_request('缺1奶', 'expressive', context))
        self.app.poll()
        args = self.app.pool.calls[0][0]
        self.assertEqual(args[0], '缺1奶')
        self.assertEqual(args[4], context)

    def test_game_checkbox_overrides_desktop_and_applies_context_settings(self):
        self.app.expressive.set(False)
        self.app.context.set('Windows补充')
        self.app.clipboard.copy(make_request('缺1奶', 'expressive', '地点：西部荒野'))
        self.app.poll()
        args = self.app.pool.calls[-1][0]
        self.assertEqual((args[3], args[4]), ('expressive', 'Windows补充\n地点：西部荒野'))
        self.app.config = Config(include_game_context=False)
        self.app.clipboard.copy(make_request('缺1奶', 'expressive', '地点：西部荒野'))
        self.app.poll()
        self.assertEqual(self.app.pool.calls[-1][0][4], 'Windows补充')
        self.app.expressive.set(True)
        def forbidden(*args): raise AssertionError('Game Normal must not read Windows notes')
        self.app.context.get = forbidden
        self.app.clipboard.copy(make_request('缺1奶', 'normal'))
        self.app.poll()
        self.assertEqual(self.app.pool.calls[-1][0][3:5], ('normal', ''))

    def test_game_environment_off_does_not_even_read_windows_notes(self):
        self.app.expressive.set(True)
        def forbidden(*args): raise AssertionError('Disabled environment must not read Windows notes')
        self.app.context.get = forbidden
        self.app.clipboard.copy(make_game_request('缺1奶', 'expressive', '地点：西部荒野', False))
        self.app.poll()
        args = self.app.pool.calls[-1][0]
        self.assertEqual((args[0], args[3], args[4]), ('缺1奶', 'expressive', ''))
        self.app.pool.calls[-1][1].set_result(Rewrite('expressive', 'Need 1 healer!'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, 'Need 1 healer!')

    def test_v5_enabled_context_still_obeys_windows_attachment_setting(self):
        self.app.expressive.set(False)
        self.app.context.set('Windows补充')
        self.app.config = Config(include_game_context=False)
        self.app.clipboard.copy(make_game_request('缺1奶', 'expressive', '地点：西部荒野', True))
        self.app.poll()
        self.assertEqual(self.app.pool.calls[-1][0][3:5], ('expressive', 'Windows补充'))

    def test_game_expressive_context_edits_invalidate_even_when_desktop_is_normal(self):
        self.app.expressive.set(False)
        self.app.clipboard.copy(make_request('先杀奶', 'expressive', '地点：死亡矿井'))
        self.app.poll()
        future = self.app.pool.calls[-1][1]
        original = self.app.clipboard.text
        self.app.context.edit_modified(True)
        self.app.context_changed()
        future.set_result(Rewrite('expressive', 'Healer FIRST!'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, original)
        self.assertEqual(self.app.root.bells, 0)

    def test_context_edit_invalidates_expressive_inflight_result(self):
        self.app.expressive.set(True)
        self.app.clipboard.copy(make_request('先杀奶', 'expressive', '地点：死亡矿井'))
        self.app.poll()
        future = self.app.pool.calls[-1][1]
        original = self.app.clipboard.text
        self.app.context.edit_modified(True)
        self.app.context_changed()
        future.set_result(Rewrite('expressive', 'Healer FIRST!'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, original)
        self.assertFalse(self.app.context.edit_modified())

    def test_normal_prepare_does_not_read_background(self):
        self.app.source.set('先杀奶')
        def forbidden(*args): raise AssertionError('Normal must not read background')
        self.app.context.get = forbidden
        self.app.prepare()
        self.assertNotIn('context data', self.app.request.value)
        from companion.core import parse_request
        self.assertEqual(parse_request(self.app.request.value).context, '')

    def test_v4_uses_windows_mode_and_merges_background_only_when_expressive(self):
        self.app.expressive.set(True)
        self.app.context.set('Windows补充')
        self.app.clipboard.copy(make_desktop_request('缺1奶', '地点：西部荒野'))
        self.app.poll()
        args = self.app.pool.calls[-1][0]
        self.assertEqual(args[3], 'expressive')
        self.assertEqual(args[4], 'Windows补充\n地点：西部荒野')
        self.app.expressive.set(False)
        self.app.style_changed()
        def forbidden(*args): raise AssertionError('Normal must not read desktop context')
        self.app.context.get = forbidden
        self.app.clipboard.copy(make_desktop_request('缺1奶', '地点：西部荒野'))
        self.app.poll()
        args = self.app.pool.calls[-1][0]
        self.assertEqual((args[3], args[4]), ('normal', ''))

    def test_v4_windows_mode_change_prevents_inflight_clipboard_write_and_ding(self):
        self.app.clipboard.copy(make_desktop_request('先杀奶'))
        self.app.poll()
        future = self.app.pool.calls[-1][1]
        original = self.app.clipboard.text
        self.app.expressive.set(True)
        self.app.style_changed()
        future.set_result(Rewrite('normal', 'Healer FIRST!'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, original)
        self.assertEqual(self.app.root.bells, 0)

    def test_v4_excessive_combined_context_fails_without_an_api_call(self):
        self.app.expressive.set(True)
        self.app.context.set('x'*3000)
        self.app.clipboard.copy(make_desktop_request('hello', 'y'*2000))
        self.app.poll()
        self.assertEqual(self.app.pool.calls, [])
        self.assertIn('4000', self.app.status.value)

    def test_v4_clipboard_result_is_pure_editable_text_and_dings_once(self):
        self.app.clipboard.copy(make_desktop_request('缺1奶'))
        self.app.poll()
        future = self.app.pool.calls[-1][1]
        future.set_result(Rewrite('normal', 'Need 1 healer!'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, 'Need 1 healer!')
        self.assertEqual(self.app.root.bells, 1)
        self.app.poll()
        self.assertEqual(len(self.app.pool.calls), 1)

    def test_reply_metadata_is_not_pasted_into_the_game(self):
        self.app.clipboard.copy(make_desktop_request('别人说谢谢，怎么回'))
        self.app.poll()
        self.app.pool.calls[-1][1].set_result(Rewrite('normal', "You're welcome, folks!", task='reply'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, "You're welcome, folks!")
        self.assertIn('拟回复', self.app.status.value)
        self.assertEqual(self.app.root.bells, 1)

    def test_missing_custom_sound_does_not_undo_or_misreport_the_rewrite(self):
        future = self.copy_request()
        def unavailable(): raise OSError('Missing sound')
        self.app.notify_complete = unavailable
        future.set_result(Rewrite('normal', 'Healer FIRST!'))
        self.app.poll()
        self.assertEqual(self.app.clipboard.text, 'Healer FIRST!')
        self.assertIn('完成', self.app.status.value)
        self.assertIn('提示音不可用', self.app.status.value)
        self.assertEqual(self.app.root.bells, 0)  # No generic fallback chime.

    def test_context_policy_is_saved_without_resuming_a_paused_helper(self):
        self.app.pause()
        self.app.include_game_context.set(False)
        with tempfile.TemporaryDirectory() as temporary:
            with patch('companion.app.ROOT', Path(temporary)):
                self.app.context_policy_changed()
                import json
                saved = json.loads((Path(temporary) / 'settings.json').read_text(encoding='utf-8'))
        self.assertFalse(self.app.flow.enabled)
        self.assertFalse(self.app.config.include_game_context)
        self.assertFalse(saved['include_game_context'])
        self.assertNotIn('key', saved)


if __name__ == "__main__": unittest.main()
