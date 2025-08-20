import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DEFAULT_CONFIG_PATH = Path('~/.mail_config.ini').expanduser()

version_info = json.load(BASE_DIR.joinpath('version.json').open())

__version__ = version_info['version']
