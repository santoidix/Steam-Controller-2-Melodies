"""Local dependency paths. Never ship paths.json with a release."""
import json
import os
from pathlib import Path


def config_path():
    return Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'SC2Melodies'/'paths.json'


def load():
    try:
        value=json.loads(config_path().read_text(encoding='utf-8'))
        return {k:v for k,v in value.items() if k in ('stock','ffmpeg') and isinstance(v,str)}
    except (OSError,ValueError,AttributeError):
        return {}


def save(values):
    path=config_path()
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps({k:str(v) for k,v in values.items() if k in ('stock','ffmpeg')},indent=2),encoding='utf-8')
    temporary.replace(path)
