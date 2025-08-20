import os
import click
import loguru

from mail_attach_x import version_info, DEFAULT_CONFIG_PATH
from mail_attach_x.core import MailAttachX
from mail_attach_x import util


CONTEXT_SETTINGS = dict(
    help_option_names=['-?', '-h', '--help'],
    max_content_width=120,
)


epilog = click.style('''
\n\b
example:
    # with username, password and server
    mail_attach_x -u user@domain.com -p password -s imap.domain.com
\b
    # with config file
    mail_attach_x -c config.ini
\b
    # specify number of days to search
    mail_attach_x --ndays 7
\b
    # specify output directory
    mail_attach_x -O output
\b
    # unzip zip attachments
    mail_attach_x --unzip

\x1b[3;30mcontact: {author} <{author_email}>\x1b[0m
''', fg='yellow').format(**version_info)


@click.command(
    name=version_info['prog'],
    help=click.style(version_info['desc'], italic=True, fg='cyan', bold=True),
    context_settings=CONTEXT_SETTINGS,
    epilog=epilog,
)
@click.option('-u', '--username', help='username for login')
@click.option('-p', '--password', help='password for login')
@click.option('-s', '--server', help='imap server address')
@click.option('-c', '--config-file', help='config file path', type=click.Path(), default=DEFAULT_CONFIG_PATH, show_default=True)
@click.option('-n', '--ndays', help='number of days to search', type=int, default=30, show_default=True)
@click.option('-O', '--output-dir', help='output directory to save attachments', type=click.Path(), default='attachments', show_default=True)
@click.option('-x', '--unzip', help='unzip zip attachments', is_flag=True)
@click.version_option(version=version_info['version'], prog_name=version_info['prog'])
def cli(username, password, server, config_file, ndays, output_dir, unzip):

    if username and password and server:
        mailx = MailAttachX(username=username, password=password, server=server)
    elif os.path.isfile(config_file):
        config = util.load_ini_config(config_file)
        mailx = MailAttachX(**config)
    else:
        raise click.ClickException('username, password and server are required or config file is not found')

    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True) 

    for mail in mailx.get_mail_list(ndays=ndays):
        loguru.logger.debug(mail)
        attachments = list(mailx.get_attachment_from_msg(mail['msg']))

        if attachments:
            loguru.logger.debug(f'found {len(attachments)} attachments')
        
            for attachment in attachments:
                filename, attachment_data = attachment
                output_file = os.path.join(output_dir, filename)
                util.save_attachment(attachment_data, output_file)

                if filename.endswith('.zip') and unzip:
                    util.extract_zip_file(output_file, output_dir)


def main():
    cli()


if __name__ == '__main__':
    main()
