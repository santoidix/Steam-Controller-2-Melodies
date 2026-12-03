import hashlib
import io
import os
import pathlib
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch, Mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import audio_setup
import backend
import preferences


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.source = self.root / 'steam.fw'
        self.data = b'test factory image'
        self.source.write_bytes(self.data)
        for p in (patch.object(backend, 'STOCK_HASH', hashlib.sha256(self.data).hexdigest()),
                  patch.object(backend.flash.FirmwareImage, 'parse'),
                  patch.object(backend, 'stock_candidates', return_value=[self.source]),
                  patch.object(preferences, 'config_path', return_value=self.root/'app'/'paths.json')):
            p.start(); self.addCleanup(p.stop)

    def test_preserved_copy_survives_source_removal_and_is_not_overwritten(self):
        self.assertEqual(backend.stock(), self.data)
        backup = backend.recovery_path()
        self.assertEqual(backup.read_bytes(), self.data)
        stamp = backup.stat().st_mtime_ns
        self.source.unlink()
        self.assertEqual(backend.stock(), self.data)
        self.assertEqual(backup.stat().st_mtime_ns, stamp)

    def test_corrupt_backup_is_repaired_only_from_verified_source(self):
        backend.stock()
        backend.recovery_path().write_bytes(b'corrupt')
        self.assertEqual(backend.stock(), self.data)
        backend.recovery_path().write_bytes(b'corrupt again')
        self.source.write_bytes(b'wrong firmware')
        with patch.object(backend, 'boot_device') as boot:
            with self.assertRaises(backend.UserError):
                backend.install(None, True, lambda *a: None)
            boot.assert_not_called()

    def test_copy_failure_prevents_reboot_and_flash(self):
        with patch.object(backend.tempfile, 'NamedTemporaryFile', side_effect=OSError('disk full')), \
             patch.object(backend, 'boot_device') as boot, \
             patch.object(backend.flash, 'flash_bootloader_port') as flash:
            with self.assertRaises(OSError):backend.install(None, True, lambda *a: None)
            boot.assert_not_called();flash.assert_not_called()

    def test_connection_preparation_never_reboots_or_flashes(self):
        with patch.object(backend, 'find_device', return_value=('usb', object())), \
             patch.object(backend.flash, 'send_hid_reboot_to_bootloader') as reboot, \
             patch.object(backend.flash, 'flash_bootloader_port') as flash:
            self.assertEqual(backend.prepare_connected_recovery(), backend.recovery_path())
            reboot.assert_not_called();flash.assert_not_called()


class Response(io.BytesIO):
    url = audio_setup.URL
    def __init__(self, data, length=None):
        super().__init__(data)
        self.headers = {'Content-Length':str(len(data) if length is None else length)}


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as z:
            z.writestr('build/bin/ffmpeg.exe', b'test executable')
            z.writestr('build/LICENSE', b'license text')
            z.writestr('../../outside.exe', b'never extract this')
        self.archive = data.getvalue()
        for p in (patch.object(audio_setup, 'install_dir', return_value=self.root/'ffmpeg'),
                  patch.object(audio_setup, 'SHA256', hashlib.sha256(self.archive).hexdigest())):
            p.start();self.addCleanup(p.stop)

    def test_verified_download_preserves_license_and_reuses_installed_tool(self):
        validate = Mock()
        with patch.object(audio_setup.urllib.request, 'urlopen', return_value=Response(self.archive)) as network:
            result = audio_setup.download(lambda *a:None, validate)
        self.assertEqual(pathlib.Path(result).read_bytes(), b'test executable')
        self.assertEqual((self.root/'ffmpeg'/'LICENSE').read_bytes(), b'license text')
        self.assertFalse((self.root/'outside.exe').exists())
        validate.assert_called_once();network.assert_called_once()
        with patch.dict(os.environ, {}, clear=True), patch.object(backend, 'ffmpeg', return_value=result), \
             patch.object(backend, 'validate_ffmpeg'), patch.object(audio_setup, 'download') as download:
            self.assertEqual(backend.ensure_audio(lambda *a:None), result)
            download.assert_not_called()

    def test_tampered_or_partial_download_never_executes_or_installs(self):
        for response in (Response(b'not the pinned archive'), Response(self.archive, len(self.archive)+1)):
            with patch.object(audio_setup.urllib.request, 'urlopen', return_value=response), \
                 self.subTest(length=response.headers), self.assertRaises(ValueError):
                validate=Mock()
                try:audio_setup.download(lambda *a:None,validate)
                finally:
                    validate.assert_not_called()
                    self.assertFalse(audio_setup.executable().exists())

    def test_download_failure_preserves_working_installation(self):
        audio_setup.install_dir().mkdir()
        audio_setup.executable().write_bytes(b'old valid tool')
        with patch.object(audio_setup.urllib.request, 'urlopen', side_effect=OSError('offline')):
            with self.assertRaises(OSError):audio_setup.download(lambda *a:None,Mock())
        self.assertEqual(audio_setup.executable().read_bytes(), b'old valid tool')


class AudioSelectionTests(unittest.TestCase):
    def test_hotplug_prepares_once_per_connection_and_skips_busy_operations(self):
        import tkinter as tk
        import app
        root=tk.Tk();ui=app.App(root,auto_prepare=False);root.update()
        def immediate_thread(target, **kwargs):
            return type('Immediate',(),{'start':staticmethod(target)})()
        try:
            with patch.object(app.threading,'Thread',side_effect=immediate_thread), \
                 patch.object(backend,'connection_key',return_value=(('usb',),())) as key, \
                 patch.object(backend,'prepare_connected_recovery') as prepare:
                ui.watch_connection();ui.watch_connection()
                prepare.assert_called_once()
                ui.busy=True;key.reset_mock();ui.watch_connection();key.assert_not_called()
                ui.busy=False;key.return_value=((),());ui.watch_connection()
                key.return_value=(('usb',),());ui.watch_connection()
                self.assertEqual(prepare.call_count,2)
        finally:
            for callback in root.tk.call('after','info'):root.after_cancel(callback)
            root.destroy()

    def test_file_picker_and_preview_do_not_need_factory_firmware(self):
        import tkinter as tk
        import app
        root=tk.Tk();ui=app.App(root,auto_prepare=False);root.update()
        try:
            ui.run=lambda task:task()
            with patch.object(app.filedialog,'askopenfilename',return_value='song.wav'), \
                 patch.object(backend,'ensure_audio') as prepare, \
                 patch.object(backend,'duration',return_value=3), \
                 patch.object(backend,'stock',side_effect=AssertionError('must not request firmware')):
                ui.choose();prepare.assert_called_once()
                self.assertEqual(ui.q.get_nowait(),('loaded',('song.wav',3)))
                ui.total=3
                with patch.object(backend,'convert',return_value=b'raw'), \
                     patch.object(backend,'balanced',return_value=b'preview'):
                    ui.apply_trim()
                    self.assertEqual(ui.q.get_nowait(),('file',('song.wav',b'preview',None,b'raw')))
        finally:
            for callback in root.tk.call('after','info'):root.after_cancel(callback)
            root.destroy()


if __name__ == '__main__':unittest.main()
