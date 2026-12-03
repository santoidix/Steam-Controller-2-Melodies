# Third-party provenance

`flash.py` is copied without modifications from
[mwdmwd/sc26re](https://github.com/mwdmwd/sc26re), commit
`4540904689e477f0f1a77a8c1aa52152a67b0f9c`, under AGPL-3.0-or-later.
The accompanying `LICENSE` is retained. The UI and patching backend are additions
to this project; they are not described as unmodified upstream code.

Research references:

- [SteamHapticsSinger](https://github.com/CrazyCritic89/SteamHapticsSinger)
- [SteamHapticsPlayer](https://github.com/Pixel1011/SteamHapticsPlayer)
- [SC2 research](https://github.com/CouchTurtle/sc2-research)
- [Ibex Web Utilities](https://github.com/OpenSteamController/Ibex-Web-Utilities)

Valve firmware is not included. The backend derives a callback and patched image
locally from the user's hash-verified stock firmware. Generated images must not
be added to this repository.

FFmpeg remains an external dependency; this project's release ZIP does not include it.
Automatic setup downloads Gyan's 9.0.2 essentials Windows build directly from
[gyan.dev](https://www.gyan.dev/ffmpeg/builds/), a provider linked by
[ffmpeg.org](https://ffmpeg.org/download.html). The pinned archive SHA256 is
`60f467265b1e312373dbcd92200c2618a74850f98d3d078e94296bb3fa2047ba`.
The downloaded archive's LICENSE and README.txt are preserved beside ffmpeg.exe.
Build and source references: [Gyan 9.0.2 release](https://github.com/GyanD/codexffmpeg/releases/tag/9.0.2).
Manual builds may have different licensing; retain their notices.

The portable app includes Python 3.12, Tcl/Tk, pyserial 3.5, cython-hidapi 0.15.0
and the unmodified PyInstaller 6.22.3 bootloader. Notices are in `licenses/`.
cython-hidapi uses its BSD/original permissive license alternatives.
PyInstaller's bootloader exception applies to the packaged application.
Matching application source and the build script are included in every ZIP.
