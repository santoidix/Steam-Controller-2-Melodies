import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import backend
import preferences


class SetupTests(unittest.TestCase):
    def test_corrupt_preferences_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp,'paths.json');path.write_text('{broken')
            with patch.object(preferences,'config_path',return_value=path):
                self.assertEqual(preferences.load(),{})

    def test_preferences_persist_only_dependency_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp,'paths.json')
            with patch.object(preferences,'config_path',return_value=path):
                preferences.save({'stock':'example.fw','ffmpeg':'ffmpeg.exe','unrelated':'discard'})
                self.assertEqual(preferences.load(),{'stock':'example.fw','ffmpeg':'ffmpeg.exe'})

    def test_invalid_firmware_never_saves_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp,'wrong.fw');path.write_bytes(b'not firmware')
            with patch.object(preferences,'save') as save:
                with self.assertRaises(backend.UserError):backend.configure_dependencies(stock_path=str(path))
                save.assert_not_called()

    def test_ffmpeg_must_provide_normalization_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp,'ffmpeg.exe');path.touch()
            with patch.object(backend.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout=b'no filters')),patch.object(preferences,'save') as save:
                with self.assertRaises(backend.UserError):backend.configure_dependencies(ffmpeg_path=str(path))
                save.assert_not_called()

    def test_valid_ffmpeg_selection_is_saved_without_console(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp,'ffmpeg.exe');path.touch()
            with patch.object(preferences,'load',return_value={}),patch.object(backend.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout=b'loudnorm')) as run,patch.object(preferences,'save') as save:
                backend.configure_dependencies(ffmpeg_path=str(path))
                self.assertEqual(save.call_args.args[0]['ffmpeg'],str(path.resolve()))
                self.assertEqual(run.call_args.kwargs['creationflags'],getattr(backend.subprocess,'CREATE_NO_WINDOW',0))


if __name__=='__main__':unittest.main()
