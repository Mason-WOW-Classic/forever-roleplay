"""Sound playback checks use a fake winsound; never changes mixer or plays audio."""
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from companion import notification


class NotificationTests(unittest.TestCase):
    def test_success_uses_bundled_wav_asynchronously_without_system_alias_fallback(self):
        api = types.SimpleNamespace(PlaySound=Mock(), SND_FILENAME=1, SND_ASYNC=2, SND_NODEFAULT=4)
        with patch.dict('sys.modules', {'winsound': api}):
            notification.play_completion()
        api.PlaySound.assert_called_once_with(str(notification.COMPLETION_SOUND), 7)

    def test_missing_asset_never_plays_another_system_sound(self):
        api = types.SimpleNamespace(PlaySound=Mock())
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(notification, 'COMPLETION_SOUND', Path(directory)/'absent.wav'), \
                patch.dict('sys.modules', {'winsound': api}):
            with self.assertRaises(OSError):
                notification.play_completion()
        api.PlaySound.assert_not_called()


if __name__ == '__main__':
    unittest.main()
