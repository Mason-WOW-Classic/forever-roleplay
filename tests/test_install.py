"""File-only installation checks inside temporary fake client directories."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parent.parent / 'tools'
sys.path.insert(0, str(TOOLS))
from install_addon import inspect_client, install_files


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='forever-rp-install-test-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.client = self.root / '_forever_'
        self.client.mkdir()
        (self.client / 'Wow.exe').write_bytes(b'fake test file, never executed')
        (self.client / '.flavor.info').write_text('Product Flavor!STRING:0\nwowf\n')
        (self.root / '.build.info').write_text(
            'Active!DEC:1|Version!STRING:0|Product!STRING:0\n1|1.60.1.71542|wowf\n')

    def test_client_product_and_build_are_confirmed(self):
        client, version, target = inspect_client(self.client)
        self.assertEqual(client, self.client.resolve())
        self.assertEqual(version, '1.60.1.71542')
        self.assertEqual(target.name, 'ForeverRP')
        self.assertFalse(target.exists())  # Read-only inspection.

    def test_other_game_flavor_and_unknown_interface_are_rejected(self):
        (self.client / '.flavor.info').write_text('Product Flavor!STRING:0\nwow\n')
        with self.assertRaises(ValueError): inspect_client(self.client)
        (self.client / '.flavor.info').write_text('Product Flavor!STRING:0\nwowf\n')
        (self.root / '.build.info').write_text(
            'Active!DEC:1|Version!STRING:0|Product!STRING:0\n1|1.60.2.99999|wowf\n')
        with self.assertRaises(ValueError): inspect_client(self.client)

    def test_install_backs_up_managed_files_and_preserves_unrelated_files(self):
        target = self.client / 'Interface' / 'AddOns' / 'ForeverRP'
        target.mkdir(parents=True)
        (target / 'Core.lua').write_bytes(b'old')
        (target / 'personal.txt').write_bytes(b'keep')
        source = self.root / 'new.lua'; source.write_bytes(b'new')
        backup = install_files(target, [('Core.lua', source)], self.root / 'backups')
        self.assertEqual((backup / 'Core.lua').read_bytes(), b'old')
        self.assertEqual((target / 'Core.lua').read_bytes(), b'new')
        self.assertEqual((target / 'personal.txt').read_bytes(), b'keep')

    def test_copy_failure_restores_previous_files_and_removes_partial_new_files(self):
        target = self.root / 'target'; target.mkdir()
        (target / 'Core.lua').write_bytes(b'old')
        source = self.root / 'new.lua'; source.write_bytes(b'new')
        import shutil
        copy = shutil.copyfile
        def fail_second(src, dst, **kwargs):
            if Path(dst) == target / 'Chat.lua':
                Path(dst).write_bytes(b'partial')
                raise OSError('test copy failure')
            return copy(src, dst, **kwargs)
        with patch('install_addon.shutil.copyfile', side_effect=fail_second):
            with self.assertRaises(OSError):
                install_files(target, [('Core.lua', source), ('Chat.lua', source)], self.root / 'backups')
        self.assertEqual((target / 'Core.lua').read_bytes(), b'old')
        self.assertFalse((target / 'Chat.lua').exists())

    def test_path_traversal_and_directory_replacement_are_rejected(self):
        source = self.root / 'new.lua'; source.write_bytes(b'new')
        target = self.root / 'target'; (target / 'Core.lua').mkdir(parents=True)
        for name in ('../outside.lua', 'Core.lua'):
            with self.assertRaises(ValueError):
                install_files(target, [(name, source)], self.root / 'backups')

    def test_release_entrypoints_load_the_same_existing_files_and_version(self):
        from companion import __version__
        addon = TOOLS.parent / 'addon' / 'ForeverRP'
        toc = (addon / 'ForeverRP_Forever.toc').read_text(encoding='utf-8')
        self.assertEqual(toc, (addon / 'ForeverRP.toc').read_text(encoding='utf-8'))
        self.assertIn('## Version: ' + __version__, toc)
        self.assertIn('RP.version = "' + __version__ + '"', (addon / 'Core.lua').read_text(encoding='utf-8'))
        entries = [line for line in toc.splitlines() if line and not line.startswith('#')]
        self.assertLess(entries.index('Core.lua'), entries.index('Chat.lua'))
        self.assertLess(entries.index('Chat.lua'), entries.index('UI.lua'))
        for entry in entries:
            self.assertTrue((addon / entry).is_file(), entry)


if __name__ == '__main__':
    unittest.main()
