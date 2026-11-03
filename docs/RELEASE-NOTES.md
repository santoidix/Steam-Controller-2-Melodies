# SC2Melodies 0.2.0-preview

Automatic setup and support for firmware **6ADFB8D0** in the Windows x64 startup/shutdown melody editor.

The owner confirmed a successful hardware test of the matching local candidate on
3 November 2026. The published firmware/audio code is unchanged from that candidate.
27 local software tests passed; FFmpeg download, SHA256 verification and audio
processing were exercised end to end.

- Choose audio immediately; no controller or firmware file is needed for editing and preview.
- Missing FFmpeg is downloaded automatically from gyan.dev (~109 MB), checked against
  a pinned SHA256, validated for audio normalization, and reused on later launches.
- Connecting one supported controller by USB automatically preserves the verified
  factory firmware file from Steam. This is **not a firmware dump from the controller**.
- Writing is blocked if the verified factory recovery copy cannot be saved or read.
- Manual dependency selection is still available through **⚙**.
- ON/OFF selection, three-second trimming, four volume levels and factory restoration remain available.

Download `SC2Melodies-0.2.0-preview-windows-x64.zip`, extract the entire folder,
then run `SC2Melodies.exe`. No Python or command line is needed.
Do not delete existing `%LOCALAPPDATA%\SC2Melody` history when updating.

**Requirements for writing:** Windows x64, one Steam Controller (2026), hardware
revision **74**, USB connection and supported original firmware **6ADFB8D0** in Steam
or a previously saved/selected verified copy. Valve firmware and FFmpeg binaries are
not bundled. First-time automatic FFmpeg setup requires internet; audio is processed
locally and is never uploaded.

This remains an experimental prerelease tested on one controller. Earlier startup,
shutdown and recovery tests used 6ACFF323. A separate recovery retest on 6ADFB8D0
has not been recorded; testing on a second controller is still needed.
The highest volume preset still needs hardware listening. Keep USB connected while
writing and read the recovery guide first. Other hardware/firmware is unsupported.

---

**Проверка:** владелец подтвердил работу локальной сборки на ревизии 74 с прошивкой
6ADFB8D0. Логика прошивки и обработки звука в публикации сохранена без изменений.
Для 6ACFF323 остаётся доступен выпуск 0.1.0-preview.

**Что нового:** выбирайте музыку сразу — FFmpeg скачается и настроится автоматически
(около 109 МБ). При подключении контроллера программа сама сохранит проверенный
заводской файл из Steam. Это копия файла для возврата заводских мелодий, а не
считывание установленной прошивки с контроллера. Без проверенной копии запись
заблокирована, но редактирование и прослушивание доступны.

Скачайте ZIP, распакуйте целиком и запустите `SC2Melodies.exe`. Поддержка записи:
ревизия **74**, прошивка **6ADFB8D0**, USB. Сохраните папку `%LOCALAPPDATA%\SC2Melody`
при обновлении — там находятся прежние пользовательские образы.
