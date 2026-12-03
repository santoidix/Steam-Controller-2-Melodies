# SC2Melodies 0.3.0-preview

Windows editor for Steam Controller (2026) startup and shutdown sounds.
[Русский](README.ru.md) · [Recovery](docs/RECOVERY.md) · [Credits](THIRD_PARTY.md)

**Experimental Windows preview — not yet tested on hardware.**
Targets hardware revision **74**, firmware **6AE90BC5** only.
Firmware mapping and 27 software tests passed. Hardware listening and stock
recovery with this version have not yet been verified. Unofficial project.

[Download Windows x64](https://github.com/santoidix/Steam-Controller-2-Melodies/releases/tag/v0.3.0-preview)

| App release | Hardware revision | Firmware |
| --- | --- | --- |
| [0.3.0-preview](https://github.com/santoidix/Steam-Controller-2-Melodies/releases/tag/v0.3.0-preview) | 74 | 6AE90BC5 |
| [0.2.0-preview](https://github.com/santoidix/Steam-Controller-2-Melodies/releases/tag/v0.2.0-preview) | 74 | 6ADFB8D0 |
| [0.1.0-preview](https://github.com/santoidix/Steam-Controller-2-Melodies/releases/tag/v0.1.0-preview) | 74 | 6ACFF323 |

Choose the release matching the installed firmware. Earlier hardware tests do not
establish hardware compatibility of this release.

Extract the entire folder and run `SC2Melodies.exe`. Keep `_internal` beside it.
Close Steam and connect one controller directly by USB to install sounds.
Choose ON/OFF, select audio, trim to at most three seconds, select one of four
volume levels and preview. Press ↓ USB to install; keep USB connected until done.
Press ↶ to restore both factory melodies. Read the recovery guide first.

FFmpeg downloads automatically from gyan.dev when missing and is verified with
a pinned SHA256. Audio is processed locally. The verified factory firmware from
Steam is preserved in `%LOCALAPPDATA%\SC2Melodies\recovery`. This is a copy of
Steam's file, not a controller memory dump. Writing requires a verified copy.
Manual dependency paths are available through ⚙.

Keep `%LOCALAPPDATA%\SC2Melody` when updating: its saved custom images allow the
app to preserve the other melody. Migration across firmware versions requires
compatibility checks. This app is not a firmware upgrade or downgrade tool.

Required factory file: `IBEX_FW_6AE90BC5.fw`, SHA256:
`bc590009cb3dfa646073581aa4f9484af68f47313deb56c77ef9f064deec3a4d`.

For development use Python 3.12 on Windows, install `requirements.txt` and run
`app.py`. Tests: `python -m unittest discover -s tests -v`. Firmware/audio tests
require `SC2_STOCK_FIRMWARE` and `SC2_FFMPEG`; all hardware writes are mocked.
Build: install `requirements-build.txt`, then run `python build_release.py`.
Firmware, FFmpeg and personal audio are excluded from distribution.
Application code: AGPL-3.0-or-later; see LICENSE and THIRD_PARTY.md.
