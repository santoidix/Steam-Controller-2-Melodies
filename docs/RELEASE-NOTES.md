# SC2Melodies 0.3.0-preview

**Experimental Windows preview — software-validated, not yet tested on a controller.**

This release targets Steam Controller (2026), hardware revision **74**, firmware
**6AE90BC5**. Audio callback addresses, playback calls, the melody script table and
ordinary power-off delay were mapped against the new hash-verified factory image.
Unsupported hardware and firmware remain blocked.

All **27 local tests passed**, including firmware/audio integration tests with the
new factory file and FFmpeg. Offline checks compared audio playback code and all
eight original script sequences, checked generated images and verified the changed
bytes were confined to the intended patch locations. The local packaged app also
passed its UI smoke check and archive integrity check. These are software checks;
USB installation, listening and stock recovery on 6AE90BC5 remain unverified.

The editor retains ON/OFF selection, three-second trimming, four volume levels,
loudness normalization, automatic FFmpeg setup and preservation of the verified
factory file from Steam. This preserved file is not a dump of controller memory.

Download `SC2Melodies-0.3.0-preview-windows-x64.zip`, extract the entire folder and
run `SC2Melodies.exe`. Keep `_internal` beside it. Close Steam and connect directly
by USB for writing. Keep USB connected until completion and read the recovery guide.

Required factory file: `IBEX_FW_6AE90BC5.fw`. The app verifies its SHA256 and blocks
writing if no verified recovery file is available. Firmware, FFmpeg and personal
audio are not bundled; first-time automatic FFmpeg setup requires internet.

Choose the app version matching the controller firmware: 0.3.0 for 6AE90BC5,
0.2.0 for 6ADFB8D0, 0.1.0 for 6ACFF323. This app is not a firmware upgrade or
downgrade tool. Keep `%LOCALAPPDATA%\SC2Melody` history when updating.
Automatic migration of custom sounds across firmware versions is not included:
after a Steam firmware update, choose and install your audio files again.

---

**Экспериментальная версия: программные проверки пройдены, на контроллере
эта версия пока не проверена.**

Добавлена работа с прошивкой **6AE90BC5**, ревизией **74**. Обновлены адреса
обработчиков мелодий и задержки выключения. Пройдены 27 локальных тестов,
проверка запуска собранного приложения и целостности архива.
Запись по USB, прослушивание и возврат заводской прошивки на этой версии
ещё требуют проверки на контроллере.

Скачайте ZIP, распакуйте всю папку и запустите `SC2Melodies.exe`.
Автоматическая настройка FFmpeg и сохранение заводского файла из Steam сохранены.
Проверенная копия заводского файла обязательна для записи; это не копия памяти
контроллера. Для старых прошивок используйте соответствующий предыдущий выпуск.

Автоматического переноса мелодий между версиями прошивки в программе нет.
После обновления Steam выберите аудиофайлы и установите их заново.
Не удаляйте папку истории `%LOCALAPPDATA%\SC2Melody`.
