import os
import pathlib
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace as Device
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import backend


def usb(serial='TEST-CONTROLLER', revision=74, timestamp=0x6ae90bc5):
    return Device(type_id=backend.flash.TYPE_TRITON_USB, serial_number=serial,
                  hardware_id=revision, current_ts=timestamp)


class DeviceTests(unittest.TestCase):
    def setUp(self):
        self.ports = patch.object(backend.flash, 'list_bootloader_ports', return_value=[])
        self.ports.start()
        self.addCleanup(self.ports.stop)

    def test_accepts_different_serials_for_supported_hardware(self):
        for serial in ('TEST-ONE', 'TEST-TWO'):
            with patch.object(backend.flash, 'enumerate_hid_devices', return_value=[usb(serial)]):
                self.assertEqual(backend.find_device()[1].serial_number, serial)

    def test_rejects_ambiguous_selection(self):
        with patch.object(backend.flash, 'enumerate_hid_devices', return_value=[usb('A'), usb('B')]):
            with self.assertRaises(backend.UserError):
                backend.find_device()

    def test_rejects_unsupported_or_unidentifiable_devices(self):
        for device in (usb(revision=75), usb(timestamp=1), usb(serial=''), usb(serial='None')):
            with patch.object(backend.flash, 'enumerate_hid_devices', return_value=[device]):
                with self.assertRaises(backend.UserError):
                    backend.find_device()

    def test_bootloader_revision_and_serial_checked(self):
        for kind, revision, serial in (('proteus',74,'A'), ('ibex',75,'A'), ('ibex',74,'None')):
            with self.assertRaises(backend.UserError):
                backend.check_device(Device(fw_class=kind,hw_id=revision,unit_serial=serial))

    def test_reboot_follows_selected_serial(self):
        wrong=Device(fw_class='ibex',hw_id=74,unit_serial='OTHER')
        right=Device(fw_class='ibex',hw_id=74,unit_serial='SELECTED')
        with patch.object(backend,'find_device',return_value=('usb',usb('SELECTED'))), \
             patch.object(backend.flash,'send_hid_reboot_to_bootloader') as reboot, \
             patch.object(backend.flash,'list_bootloader_ports',return_value=[('mock1','ibex'),('mock2','ibex')]), \
             patch.object(backend.flash,'query_boot_info',side_effect=[wrong,right]):
            self.assertIs(backend.boot_device(lambda *args:None),right)
            reboot.assert_called_once()

    def test_stock_verified_before_device_access(self):
        with patch.object(backend,'stock',side_effect=backend.UserError('missing')), \
             patch.object(backend,'boot_device') as boot:
            with self.assertRaises(backend.UserError):
                backend.install(None,True,lambda *args:None)
            boot.assert_not_called()


@unittest.skipUnless(os.environ.get('SC2_STOCK_FIRMWARE') and os.environ.get('SC2_FFMPEG'),
                     'Set local firmware and FFmpeg paths to run image/audio tests')
class FirmwareTests(unittest.TestCase):
    def test_two_maximum_clips_fit_and_round_trip(self):
        data=backend.build_pair(b'\xff'*24000,b'\xff'*24000)
        backend.flash.FirmwareImage.parse(pathlib.Path('test.fw'),data)
        self.assertLess(backend.BASE+len(data)-32,0x78000)
        pair=backend.extract_pair(data)
        self.assertEqual(len(pair['startup']),24000)
        self.assertEqual(len(pair['shutdown']),24000)
        self.assertEqual(data[32+0x1d8a2-backend.BASE:32+0x1d8a6-backend.BASE],backend._mov_r2(106496))

    def test_overlong_audio_blocked(self):
        with self.assertRaises(backend.UserError):
            backend.build_pair(shutdown=b'\xff'*24001)

    def test_install_preserves_other_clip_and_restore(self):
        with tempfile.TemporaryDirectory() as directory:
            info=Device(port='MOCK',raw_response=b'\0'*4+backend.stock()[:32])
            images=[]
            def write(port,fw):
                self.assertEqual(port,'MOCK')
                images.append(fw.header+fw.payload)
                info.raw_response=b'\0'*4+images[-1][:32]
            with patch.object(backend,'state_dir',return_value=pathlib.Path(directory)), \
                 patch.object(backend,'boot_device',return_value=info), \
                 patch.object(backend.flash,'boot_info_to_json',return_value={'port':'MOCK'}), \
                 patch.object(backend.flash,'flash_bootloader_port',side_effect=write):
                backend.install(None,False,lambda *a:None,samples=b'\xff'*8000,target='startup')
                backend.install(None,False,lambda *a:None,samples=b'\xff'*16000,target='shutdown')
                pair=backend.extract_pair(images[-1])
                self.assertEqual(len(pair['startup']),8000)
                self.assertEqual(len(pair['shutdown']),16000)
                info.raw_response=b'\0'*36
                with self.assertRaises(backend.UserError):
                    backend.install(None,False,lambda *a:None,samples=b'\xff'*8000)
                self.assertEqual(len(images),2)
                backend.install(None,True,lambda *a:None)
                self.assertEqual(images[-1],backend.stock())


if __name__=='__main__':
    unittest.main()
