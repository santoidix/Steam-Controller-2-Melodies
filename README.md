# SC2Melodies

A minimal Windows editor for Steam Controller power-on and power-off melodies.

[Русский](README.ru.md) · [Recovery](docs/RECOVERY.md) · [Credits](THIRD_PARTY.md)

**Experimental Windows preview.** [Downloads](https://github.com/santoidix/SC2Melodies/releases)
Power-on, power-off and stock recovery were tested by the author on one
Steam Controller (2026), hardware revision **74**, firmware **6ACFF323**.
`ibex` is the device's firmware class reported by its bootloader. The generalized
device detection in this source preview has software tests only. Other revisions
and firmware versions are unsupported. This is an unofficial project, not a Valve product.

## Features

- Separate power-on and power-off melody selection.
- Audio file picker, trim editor (up to **3 seconds per melody**), preview and progress bar.
- Loudness normalization for custom clips; actual perceived volume depends on the sound.
- Four shared volume presets, loudest to quietest: **Max → Loud → Medium → Quiet**.
  Max targets 3 LU above the previous maximum, with a -1 dBTP peak target.
  Loud retains the previous maximum (-17 LUFS / -3 dBTP); Medium and Quiet
  attenuate that by 3 and 6 dB. Peak limiting can reduce the gain on transient
  material. This is the app's maximum preset, not a measured hardware limit.
- Icon-based interface with Russian and English tooltips and confirmations.
- Steam-inspired dark theme with blue accents and visible selected presets.
- Restore both factory melodies by restoring the supported stock firmware.

Installation writes modified application firmware over **USB**. The Puck is not
used for writing. Keep USB connected until completion. Stock recovery was tested
on the author's controller; recovery after every possible failure is not guaranteed.

## Download and run

Download the Windows x64 ZIP from Releases, extract the **entire folder**, and run
`SC2Melodies.exe`. Keep `_internal` beside it. Python and a terminal are not needed.

Use **⚙** to select `ffmpeg.exe` from an extracted Windows FFmpeg build; the dialog
links to the official download page. The app looks for the exact supported stock
firmware in Steam. You can also select your own copy in the same dialog.
No firmware or FFmpeg binary is downloaded by the app.

## Running from source

For developers: Windows, Python **3.12** with Tk, and FFmpeg with `loudnorm` support.
Install dependencies with `python -m pip install -r requirements.txt` and run
`python app.py`. The UI itself does not require a terminal after packaging.

The app looks for `IBEX_FW_6ACFF323.fw` in the current user's Steam installation
(`bin/hardwareupdater`), then in the default Steam installation. It checks SHA256:

```text
44abd173c236ed43c424932f4b8d83f826d5a71a97a0f0b182427dfbc125dc7d
```

If Steam no longer supplies this exact version, the preview cannot proceed.
Do not rename or substitute a newer firmware image. Developers may set
`SC2_STOCK_FIRMWARE` to their own copy of that exact file.
FFmpeg may be selected in **⚙**, placed on `PATH`, or selected via `SC2_FFMPEG`.
Neither Valve firmware nor FFmpeg binaries are included in this repository.

## Using the editor

1. Close Steam and connect **one** supported controller by USB.
2. Select **ON** for power-on or **OFF** for power-off.
3. Click **＋ ♫**, choose a file, adjust start and length, then click **✂**.
4. Select a volume level for both custom melodies; changing it automatically
   reprocesses the selected source clip. Click **▶** to preview through the PC.
   This is not a controller speaker simulation.
5. Click **↓ USB**, read the confirmation, then wait until writing finishes.
6. Power-cycle the controller to check the result. **↶** restores stock firmware
   and both original melodies.

The app preserves the other custom melody using the matching firmware image
stored in `%LOCALAPPDATA%\SC2Melody`. Keep this folder when moving installations.
The preserved custom clip is normalized to the selected volume too. A stock melody
stays unchanged until replaced with custom audio. Volume changes on the controller
take effect only after installing; selecting a preset alone does not write anything.
If the current image is not recognized or its saved copy is missing, installation
is blocked; restore stock first if you accept losing both custom melodies.
This is not a backup of arbitrary controller firmware or all controller settings.

## Development and packaging

Run `python -m unittest discover -s tests -v` and `python app.py --smoke-ui`.
Firmware/audio tests require the local dependencies above; all writes in tests are mocked.

Build a windowed application with Python 3.12:

```powershell
python -m pip install -r requirements-build.txt
python build_release.py
```

The build includes matching application source, notices and a SHA256 checksum.
It excludes Valve firmware, FFmpeg and personal audio. Testing on a second controller,
hardware listening at the new maximum and complete bilingual technical errors remain
preview limitations. See [release notes](docs/RELEASE-NOTES.md).

## Privacy and reports

Dependency paths are saved locally in `%LOCALAPPDATA%\SC2Melodies\paths.json`.

Audio processing happens locally. The app makes no network requests. Generated
firmware contains the selected audio; local diagnostic JSON contains controller
serial numbers. **Do not upload these files in bug reports.** Report the app version,
Windows version, hardware revision, firmware version, steps and error message,
with serial numbers and personal paths removed.

## License

Application code is provided under **AGPL-3.0-or-later**. See [LICENSE](LICENSE)
and [third-party provenance](THIRD_PARTY.md). This license does not grant rights
to Valve firmware, user audio, or separately obtained third-party binaries.
