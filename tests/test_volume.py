import array
import math
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import backend


def rms(samples,rate=8000):
    data=subprocess.run([backend.ffmpeg(),'-v','error','-f','mulaw','-ar',str(rate),'-ac','1','-i','pipe:0','-f','s16le','pipe:1'],input=samples,capture_output=True,check=True).stdout
    values=array.array('h',data)
    return 20*math.log10(max(1,math.sqrt(sum(x*x for x in values)/len(values)))/32768)


class ValidationTests(unittest.TestCase):
    def test_invalid_volume_cannot_reboot_controller(self):
        with patch.object(backend,'boot_device') as boot:
            with self.assertRaises(backend.UserError):
                backend.install(None,False,lambda *args:None,volume='unknown')
            boot.assert_not_called()


@unittest.skipUnless(os.environ.get('SC2_STOCK_FIRMWARE') and os.environ.get('SC2_FFMPEG'),
                     'Local firmware and FFmpeg required')
class AudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=subprocess.run([backend.ffmpeg(),'-v','error','-f','lavfi','-i','sine=frequency=650:duration=3','-ar','8000','-ac','1','-f','mulaw','pipe:1'],capture_output=True,check=True).stdout

    def test_four_distinct_levels_in_preview_and_written_images(self):
        preview=[];installed=[]
        for level in ('max','high','medium','quiet'):
            preview.append(rms(backend.balanced(self.raw,volume=level)))
            image=backend.build_pair(startup=self.raw,shutdown=self.raw,volume=level)
            pair=backend.extract_pair(image)
            self.assertEqual(len(pair['startup']),24000)
            self.assertEqual(pair['startup'],pair['shutdown'])
            installed.append(rms(pair['startup']))
        for values in (preview,installed):
            for first,second in zip(values,values[1:]):
                self.assertAlmostEqual(first-second,3,delta=.15)

    def test_selected_level_applies_to_preserved_clip_and_restore(self):
        with tempfile.TemporaryDirectory() as directory:
            original=backend.build_pair(startup=self.raw,shutdown=self.raw,volume='max')
            pathlib.Path(directory,'melody-before.fw').write_bytes(original)
            info=SimpleNamespace(port='MOCK',raw_response=b'\0'*4+original[:32])
            written=[]
            with patch.object(backend,'state_dir',return_value=pathlib.Path(directory)), \
                 patch.object(backend,'boot_device',return_value=info), \
                 patch.object(backend.flash,'boot_info_to_json',return_value={}), \
                 patch.object(backend.flash,'flash_bootloader_port',side_effect=lambda port,fw:written.append(fw.header+fw.payload)):
                backend.install(None,False,lambda *args:None,samples=self.raw,target='startup',volume='quiet')
                pair=backend.extract_pair(written[-1])
                self.assertAlmostEqual(rms(pair['startup']),rms(pair['shutdown']),delta=.15)
                previous=backend.extract_pair(original)
                self.assertAlmostEqual(rms(previous['shutdown'])-rms(pair['shutdown']),9,delta=.2)
                backend.install(None,True,lambda *args:None,volume='quiet')
                self.assertEqual(written[-1],backend.stock())


class InterfaceTests(unittest.TestCase):
    def test_selection_reprocesses_original_and_locks_during_work(self):
        import tkinter as tk
        import app
        root=tk.Tk()
        ui=app.App(root,auto_prepare=False)
        try:
            root.update()
            root.geometry('520x790');root.update()
            self.assertEqual(len(ui.volume_buttons),4)
            for widget in list(ui.volume_buttons.values())+[ui.restore]:
                self.assertTrue(widget.winfo_ismapped())
                self.assertLessEqual(widget.winfo_rooty()+widget.winfo_height(),root.winfo_rooty()+root.winfo_height())
            ui.path='original.wav';ui.total=3
            ui.run=lambda task:task()
            with patch.object(app.winsound,'PlaySound'), \
                 patch.object(backend,'convert',return_value=b'original') as convert, \
                 patch.object(backend,'balanced',return_value=b'preview') as balanced, \
                 patch.object(backend,'build',return_value=b'image'), \
                 patch.object(backend,'install') as install, \
                 patch.object(app.messagebox,'askyesno',return_value=True) as confirm:
                for level in ('quiet','max'):
                    ui.volume_buttons[level].invoke()
                    balanced.assert_called_with(b'original',volume=level)
                    kind,data=ui.q.get_nowait()
                    self.assertEqual(kind,'file')
                    ui.path,ui.samples,ui.image,ui.raw_samples=data
                self.assertEqual(convert.call_count,2)
                ui.volume.set('quiet')
                ui.volume_changed()
                _,data=ui.q.get_nowait()
                ui.path,ui.samples,ui.image,ui.raw_samples=data
                ui.start_install(False)
                self.assertEqual(install.call_args.kwargs['volume'],'quiet')
                self.assertEqual(install.call_args.kwargs['samples'],b'original')
                self.assertIn('Тихо',confirm.call_args.args[1])
            ui.switch_language()
            self.assertIn('Quiet',ui.volume_buttons['quiet']['text'])
            ui.setbusy(True)
            self.assertTrue(all(str(w['state'])=='disabled' for w in ui.volume_buttons.values()))
            ui.setbusy(False)
            self.assertTrue(all(str(w['state'])=='normal' for w in ui.volume_buttons.values()))
        finally:
            for callback in root.tk.call('after','info'):root.after_cancel(callback)
            root.destroy()


if __name__=='__main__':unittest.main()
