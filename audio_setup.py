"""Download one pinned FFmpeg build; never download firmware or send audio."""
import hashlib
import pathlib
import shutil
import tempfile
import time
import urllib.request
import urllib.parse
import zipfile

import preferences

VERSION = '9.0.2'
URL = 'https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.0.2-essentials_build.zip'
SHA256 = '60f467265b1e312373dbcd92200c2618a74850f98d3d078e94296bb3fa2047ba'
MAX_DOWNLOAD = 200 * 1024 * 1024
MAX_FILE = 350 * 1024 * 1024


def install_dir():
    return preferences.config_path().parent / 'tools' / ('ffmpeg-' + VERSION)


def executable():
    return install_dir() / 'ffmpeg.exe'


def extract_verified(archive, destination):
    with archive.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    if digest != SHA256:
        raise ValueError('FFmpeg: SHA256 mismatch / Контрольная сумма загрузки не совпала.')
    with zipfile.ZipFile(archive) as package:
        # Do not extract arbitrary paths, links, or other executables.
        binaries = [i for i in package.infolist() if i.filename.endswith('/bin/ffmpeg.exe')]
        if len(binaries) != 1:
            raise ValueError('FFmpeg: unexpected archive / Неизвестный формат архива.')
        selected = [(binaries[0], 'ffmpeg.exe')]
        for name in ('LICENSE', 'README.txt'):
            matches = [i for i in package.infolist() if pathlib.PurePosixPath(i.filename).name == name]
            if len(matches) == 1:
                selected.append((matches[0], name))
        for info, name in selected:
            if not 0 < info.file_size <= MAX_FILE or info.is_dir():
                raise ValueError('FFmpeg: invalid file size.')
            with package.open(info) as source, (destination / name).open('wb') as target:
                shutil.copyfileobj(source, target)


def download(progress, validate):
    folder = install_dir()
    folder.parent.mkdir(parents=True, exist_ok=True)
    progress(0, 'FFmpeg: загрузка с gyan.dev… / Downloading from gyan.dev…')
    with tempfile.TemporaryDirectory(prefix='ffmpeg-download-', dir=folder.parent) as temporary:
        staging = pathlib.Path(temporary)
        archive = staging / 'download.zip'
        request = urllib.request.Request(URL, headers={'User-Agent': 'SC2Melodies/0.2.0'})
        deadline = time.monotonic() + 300
        with urllib.request.urlopen(request, timeout=20) as response, archive.open('wb') as target:
            if urllib.parse.urlsplit(response.url).scheme != 'https':
                raise ValueError('FFmpeg: HTTPS is required.')
            total = int(response.headers.get('Content-Length', '0'))
            if total > MAX_DOWNLOAD:
                raise ValueError('FFmpeg: archive too large.')
            received = 0
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                received += len(block)
                if received > MAX_DOWNLOAD or time.monotonic() > deadline:
                    raise ValueError('FFmpeg: download limit exceeded. Retry / Повторите загрузку.')
                target.write(block)
                percent = min(85, received * 85 / total) if total else 0
                progress(percent, f'FFmpeg: {received // (1024 * 1024)} MB' + (f' / {total // (1024 * 1024)} MB' if total else ''))
            if total and received != total:
                raise ValueError('FFmpeg: incomplete download / Неполная загрузка. Повторите.')
        progress(88, 'FFmpeg: проверка SHA256… / Verifying SHA256…')
        extract_verified(archive, staging)
        progress(95, 'FFmpeg: проверка обработки звука… / Checking audio support…')
        validate(staging / 'ffmpeg.exe')
        folder.mkdir(parents=True, exist_ok=True)
        # Publish only fully downloaded, verified and runnable files.
        for name in ('LICENSE', 'README.txt', 'ffmpeg.exe'):
            source = staging / name
            if source.is_file():
                source.replace(folder / name)
    progress(100, 'FFmpeg готов / FFmpeg ready')
    return str(executable())
