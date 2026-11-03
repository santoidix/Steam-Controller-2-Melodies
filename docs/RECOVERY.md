# Stock recovery / Восстановление

Recovery writes the exact supported stock application firmware and removes both
custom melodies. It is not a backup of arbitrary firmware or all settings.
On USB detection the app preserves the verified factory file from Steam under
`%LOCALAPPDATA%\SC2Melodies\recovery`. It does not read firmware out of the controller.
The preserved copy remains usable if Steam later removes that file. Missing or
corrupt recovery data blocks writing unless a valid original can be found again.
It requires Steam Controller (2026), hardware revision 74 (firmware class `ibex`), a working bootloader, and the local
hash-verified stock image. Recovery intentionally accepts an unknown/damaged
application header on that hardware so an interrupted write can be repaired.
Do not use it to downgrade an otherwise working controller with newer firmware.

1. Close Steam and connect only the intended controller by USB.
2. In the editor press **↶**, read the confirmation and continue.
3. Keep USB connected and wait for completion. Then power-cycle the controller.
4. If normal USB detection fails: turn the controller off, hold **View + Menu + A**,
   press **Steam**, then connect USB. View and Menu are the two small buttons
   to the left and right of the central Steam button. Retry **↶**.

If the bootloader is not detected or recovery fails, stop and report the error
with serial numbers removed. Do not try images for other revisions.

---

Восстановление записывает штатную прошивку поддерживаемой версии и удаляет обе
пользовательские мелодии. При обнаружении USB заводской файл из Steam сохраняется
в `%LOCALAPPDATA%\SC2Melodies\recovery`. Это не копия памяти контроллера.
Сохранённый файл проверяется перед записью; его отсутствие или повреждение
блокирует запись, если оригинал больше не удаётся найти.

Восстановление удаляет обе
пользовательские мелодии. Нужны ревизия 74, рабочий загрузчик и оригинальный файл
прошивки с проверенной контрольной суммой. Не используйте эту функцию для
понижения версии исправного контроллера с более новой прошивкой.

Закройте Steam, подключите только нужный контроллер по USB и нажмите **↶**.
Дождитесь окончания, затем выключите и включите контроллер.
Если он не обнаружен: на выключенном контроллере удерживайте **View + Menu + A**,
нажмите **Steam**, затем подключите USB. View и Menu — две маленькие кнопки
слева и справа от центральной кнопки Steam. Повторите восстановление.

Если загрузчик не появился или восстановление завершилось ошибкой, сохраните
текст ошибки без серийного номера. Не используйте прошивки других ревизий.
