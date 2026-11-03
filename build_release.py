"""Build a portable Windows preview with no firmware, FFmpeg, or personal audio."""
import argparse
import hashlib
import pathlib
import shutil
import subprocess
import sys
import zipfile

ROOT=pathlib.Path(__file__).resolve().parent
VERSION='0.2.0-preview'


def sources():
    allowed={'.py','.md','.txt','.yml','.yaml'}
    for path in ROOT.rglob('*'):
        relative=path.relative_to(ROOT)
        if any(p in ('.git','__pycache__','.venv','build','dist') for p in relative.parts):continue
        if path.is_file() and (path.suffix in allowed or path.name in ('LICENSE','.gitignore','.python-version')):
            yield path,relative


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=pathlib.Path,default=ROOT/'dist')
    args=parser.parse_args();output=args.output.resolve();output.mkdir(parents=True,exist_ok=True)
    subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--windowed','--onedir','--name','SC2Melodies','--distpath',str(output),'--workpath',str(ROOT/'build'),'--specpath',str(ROOT/'build'),'--hidden-import','hid','--hidden-import','serial.tools.list_ports_windows',str(ROOT/'app.py')],check=True)
    app=output/'SC2Melodies'
    for name in ('LICENSE','README.md','README.ru.md','THIRD_PARTY.md'):
        shutil.copy2(ROOT/name,app/name)
    shutil.copytree(ROOT/'licenses',app/'licenses',dirs_exist_ok=True)
    for path,relative in sources():
        destination=app/'source'/relative;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,destination)
    forbidden={'.fw','.mp3','.wav','.flac','.m4a','.ogg'}
    for path in app.rglob('*'):
        if path.is_file() and (path.suffix.lower() in forbidden or path.name.lower() in ('ffmpeg.exe','paths.json','last-bootloader-info.json')):
            raise RuntimeError(f'Private/external asset in release: {path.relative_to(app)}')
    subprocess.run([str(app/'SC2Melodies.exe'),'--smoke-ui'],check=True,timeout=20)
    archive=output/f'SC2Melodies-{VERSION}-windows-x64.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for path in sorted(app.rglob('*')):
            if path.is_file():z.write(path,path.relative_to(output))
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise RuntimeError('Corrupt archive')
    checksum=archive.with_suffix('.sha256')
    checksum.write_text(hashlib.sha256(archive.read_bytes()).hexdigest()+'  '+archive.name+'\n',encoding='ascii')
    print(archive)


if __name__=='__main__':main()
