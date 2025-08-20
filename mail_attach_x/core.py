import email

from dateutil.parser import parse as date_parse
from imapclient import IMAPClient
import loguru

from . import util


class MailLoginError(Exception):
    pass


class MailAttachX(object):
    def __init__(self, username, password, server, **kwargs):
        self.username = username
        self.password = password
        self.server = server
        self._client = None

    @property
    def client(self):
        if self._client is None:
            try:
                self._client = IMAPClient(self.server)
                self._client.login(self.username, self.password)
            except Exception as e:
                raise MailLoginError(f'login failed: {e}')
        return self._client

    def get_mail_list(self, folder='INBOX', ndays=7, criteria=None):
        self.client.select_folder(folder, readonly=True)
        if criteria is None:
            since = util.get_since_date(ndays)
            criteria = [u'SINCE', since]
        messages = self.client.search(criteria)
        loguru.logger.debug(f'found {len(messages)} emails')

        for uid, message_data in self.client.fetch(messages, ['RFC822']).items():
            raw_email = message_data[b'RFC822']
            msg = email.message_from_bytes(raw_email)

            subject = util.decode_mime_words(msg.get('Subject'))
            from_ = util.decode_mime_words(msg.get('From'))
            date = date_parse(msg.get('Date')).strftime('%F %T')

            yield {
                'uid': uid,
                'subject': subject,
                'from': from_,
                'date': date,
                'msg': msg,
            }

    def get_attachment_from_msg(self, msg):
        for part in msg.walk():
            content_disposition = part.get('Content-Disposition', '')
            if part.get_content_maintype() == 'multipart':
                continue
            if 'attachment' in content_disposition:
                filename = part.get_filename()
                if filename:
                    filename = util.decode_mime_words(filename)
                    attachment_data = part.get_payload(decode=True)
                    yield filename, attachment_data


