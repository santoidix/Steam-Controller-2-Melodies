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

FFmpeg is a separately installed dependency. Its license depends on its build
configuration. This project does not redistribute FFmpeg.

The portable app includes Python 3.12, Tcl/Tk, pyserial 3.5, cython-hidapi 0.15.0
and the unmodified PyInstaller 6.22.3 bootloader. Notices are in `licenses/`.
cython-hidapi uses its BSD/original permissive license alternatives.
PyInstaller's bootloader exception applies to the packaged application.
Matching application source and the build script are included in every ZIP.
