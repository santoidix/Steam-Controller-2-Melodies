# Release process

Build a public portable preview with `python build_release.py`. The ZIP includes
matching application source, dependency notices and a SHA256 checksum. It excludes
Valve firmware, FFmpeg and user audio. Do not publish the personal development builds.

The current release is **0.3.0-preview**. See [release notes](RELEASE-NOTES.md).
The GitHub Actions workflow builds on Windows and publishes each version once;
subsequent runs do not replace an existing release.

Before a stable release:

- Complete USB installation, power-on/off listening and stock recovery tests on 6AE90BC5.
- Test selection, both melodies and recovery on a second revision-74 controller.
- Listen to all four volume levels on hardware, including the new maximum.
- Exercise setup and installation on a clean Windows machine.
- Finish translation of all technical errors.

Never claim compatibility with other revisions or firmware versions without validation.
Never add generated firmware, local preferences or diagnostics to Git.
