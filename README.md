# A tool for downloading attachments from your mail box.

## Installation

```bash
pip install mail-attach-x
```

## Usage

### Use in CMD

```bash
mail_attach_x --help

mail_attach_x --version

# with username, password and server
mail_attach_x -u user@domain.com -p password -s imap.domain.com

# with config file
mail_attach_x -c config.ini

# specify number of days to search
mail_attach_x --ndays 7

# specify output directory
mail_attach_x -O output

# unzip zip attachments
mail_attach_x --unzip
```

### Use in Python

```python
import os
from mail_attach_x import util
from mail_attach_x.core import MailAttachX

mailx = MailAttachX(username='user@domain.com', password='password', server='imap.domain.com')

for mail in mailx.get_mail_list(ndays=ndays):
    print(mail)
    attachments = list(mailx.get_attachment_from_msg(mail['msg']))
    if attachments:
        for attachment in attachments:
            filename, attachment_data = attachment
            output_file = os.path.join(output_dir, filename)
            util.save_attachment(attachment_data, output_file)
            if filename.endswith('.zip'):
                util.extract_zip_file(output_file, output_dir)
```

## Config file example

> default path: `~/.mail_config.ini`

```ini
[default]
username = user@domain.com
password = password
server = imap.domain.com
```
