from configparser import ConfigParser
import pytz
import zipfile
from datetime import datetime, timedelta
from email.header import decode_header
import loguru


def extract_zip_file(zip_path, extract_to, encoding='gbk'):
    """extract zip file to a directory
    """
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        for member in zip_ref.infolist():
            member.filename = member.filename.encode('cp437').decode(encoding)
            zip_ref.extract(member, extract_to)
    loguru.logger.debug(f'zip file has been extracted to: {extract_to}')


def get_since_date(n=30):
    """get since date for imap search
    """
    today = datetime.now(pytz.utc)
    since = today - timedelta(days=n)
    return since.strftime("%d-%b-%Y")


def decode_mime_words(text):
    """decode mime words
    """
    if not text:
        return ''
    decoded_words = decode_header(text)
    result = []
    for part, encoding in decoded_words:
        if isinstance(part, bytes):
            try:
                result.append(part.decode(encoding or 'utf-8'))
            except (LookupError, UnicodeDecodeError):
                try:
                    result.append(part.decode('latin1'))
                except:
                    result.append(part.decode('utf-8', errors='ignore'))
        else:
            result.append(part)
    return ''.join(result)


def load_ini_config(config_file_ini, section='default'):
    config = ConfigParser()
    try:
        config.read(config_file_ini)
        return dict(config.items(section))
    except Exception as e:
        loguru.logger.error(f'failed to read config file: {config_file_ini}, {e}')


def save_attachment(attachment_data, save_to):
    with open(save_to, 'wb') as f:
        f.write(attachment_data)
    loguru.logger.debug(f'attachment has been saved to: {save_to}')
