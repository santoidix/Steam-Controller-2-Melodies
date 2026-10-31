# SC2Melodies 0.1.0-preview

An experimental Windows x64 editor for Steam Controller startup and shutdown melodies.

- Steam-inspired dark interface with **⏻ ON / ⏻ OFF** selectors.
- Trim audio to up to three seconds per melody; preview before writing.
- Four shared volume levels and loudness normalization.
- Settings window for choosing FFmpeg and the supported stock firmware.
- Restore the supported stock firmware and both factory melodies.

Download `SC2Melodies-0.1.0-preview-windows-x64.zip`, extract the entire folder,
then run `SC2Melodies.exe`. No Python or command line is needed.

**Requirements:** Windows x64, one Steam Controller (2026), hardware revision **74**,
USB connection, and exact firmware **6ACFF323** in the user's Steam installation.
FFmpeg must be obtained separately; use **⚙** to choose `ffmpeg.exe`.
Valve firmware, FFmpeg binaries and example music are not included.

This is a **pre-release**. Power-on, power-off and stock recovery were verified
on one controller before the public device-selection changes. The new highest
volume preset and other controllers still need hardware listening/testing.
The public detection, setup, image generation and UI have software tests; this
does not establish compatibility with other revisions or all failure scenarios.

Keep USB connected while writing. Read the recovery guide before the first install.
Do not share local firmware history or diagnostic JSON; these contain audio and serial numbers.

---

Скачайте ZIP для Windows x64, распакуйте папку целиком и запустите `SC2Melodies.exe`.
Python и командная строка не нужны. Кнопка **⚙** позволяет выбрать FFmpeg и
оригинальную прошивку. Поддерживается только ревизия 74 и прошивка 6ACFF323.
Это предварительная версия; проверка на других экземплярах контроллера ещё нужна.
