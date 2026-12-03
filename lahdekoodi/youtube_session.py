"""Explicit YouTube session files and disposable download-engine copies."""
from pathlib import Path
from contextlib import contextmanager
import shutil
import tempfile


@contextmanager
def isolated_cookie_arguments(arguments,temporary_root=None):
    """Give download engines a disposable cookie jar, never the user's export."""
    args=list(arguments)
    positions=[i+1 for i,arg in enumerate(args[:-1]) if arg in ('--cookies','--cookie-file')]
    if not positions:
        yield args
        return
    with tempfile.TemporaryDirectory(prefix='Albumilataaja-session-',dir=temporary_root) as temporary:
        for number,position in enumerate(positions):
            source=validate_cookie_file(args[position])
            target=Path(temporary)/f'cookies-{number}.txt'
            shutil.copyfile(source,target)
            args[position]=str(target)
        yield args

def validate_cookie_file(value):
    if not value: return ''
    path=Path(value).expanduser().resolve()
    if not path.is_file(): raise ValueError('Valittua YouTube-evästetiedostoa ei löydy. Valitse se uudelleen tai poista valinta.')
    try:
        with path.open('r',encoding='utf-8-sig') as file: header=file.readline(256).strip()
    except (OSError,UnicodeError): raise ValueError('Evästetiedostoa ei voitu avata. Valitse Netscape-muotoinen cookies.txt-tiedosto.') from None
    if header not in ['# Netscape HTTP Cookie File','# HTTP Cookie File']:
        raise ValueError('Evästetiedoston pitää olla Netscape-muotoinen cookies.txt-tiedosto.')
    return str(path)

def requires_youtube_auth(line):
    text=line.casefold().replace('’',"'")
    return any(message in text for message in ["sign in to confirm you're not a bot",'sign in to confirm you are not a bot','login required','use --cookies-from-browser or --cookies for the authentication','the provided youtube account cookies are no longer valid'])

AUTH_HELP=('YouTube pyytää kirjautumista tai manuaalista varmistusta. Latausjono pysäytettiin.\n\n'
           'Avaa YouTube itse selaimessa ja tee sen pyytämä varmistus. Jos lataus tarvitsee kirjautumisistunnon, '
           'paina Tuo istunto selaimesta tai valitse YouTube-evästeet-painikkeella uusi cookies.txt-tiedosto. Paina sitten Jatka jonoa.\n\n'
           'Jo valmistuneet kappaleet säilyvät. Evästeet eivät takaa latauksen onnistumista. Älä lähetä evästetiedostoa muille.')
