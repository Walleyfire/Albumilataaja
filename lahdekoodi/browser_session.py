"""User-triggered, local YouTube cookie import with Windows-user encryption."""
import copy
import ctypes
import io
import json
import os
from pathlib import Path
import tempfile

BROWSERS={'Opera':'opera','Opera GX':'opera','Firefox':'firefox','Chrome':'chrome','Edge':'edge','Brave':'brave','Vivaldi':'vivaldi'}
MAGIC=b'ALBUMILATAAJA_SESSION\x01'


class SessionError(ValueError):
    pass


def crypt(data,encrypt):
    if os.name!='nt':raise SessionError('Selaintuonti vaatii Windowsin.')
    from ctypes import wintypes
    class Blob(ctypes.Structure):
        _fields_=[('size',wintypes.DWORD),('data',ctypes.POINTER(ctypes.c_ubyte))]
    buffer=ctypes.create_string_buffer(data)
    source=Blob(len(data),ctypes.cast(buffer,ctypes.POINTER(ctypes.c_ubyte)));result=Blob()
    library=ctypes.WinDLL('crypt32',use_last_error=True)
    function=library.CryptProtectData if encrypt else library.CryptUnprotectData
    function.argtypes=[ctypes.POINTER(Blob),ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,wintypes.DWORD,ctypes.POINTER(Blob)]
    function.restype=wintypes.BOOL
    if not function(ctypes.byref(source),None,None,None,None,1,ctypes.byref(result)):
        raise SessionError('Istuntoa ei voitu käsitellä tällä Windows-käyttäjällä. Tuo istunto uudelleen.')
    free=ctypes.WinDLL('kernel32').LocalFree;free.argtypes=[ctypes.c_void_p];free.restype=ctypes.c_void_p
    try:return ctypes.string_at(result.data,result.size)
    finally:free(ctypes.cast(result.data,ctypes.c_void_p))


def materialize_session(source,destination):
    data=Path(source).read_bytes()
    if not data.startswith(MAGIC):raise SessionError('Tuotu istunto on virheellinen. Tuo se uudelleen selaimesta.')
    plaintext=crypt(data[len(MAGIC):],False)
    if not plaintext.startswith(b'# Netscape HTTP Cookie File'):raise SessionError('Tuotu istunto on virheellinen.')
    destination=Path(destination);destination.write_bytes(plaintext)
    return str(destination)


class QuietLogger:
    def debug(self,*args,**kwargs):pass
    def info(self,*args,**kwargs):pass
    def warning(self,*args,**kwargs):pass
    def error(self,*args,**kwargs):pass


def import_session(browser,profile,destination,extractor=None):
    if browser not in BROWSERS:raise SessionError('Valitse tuettu selain.')
    from yt_dlp.cookies import extract_cookies_from_browser,YoutubeDLCookieJar
    if browser=='Opera GX' and not profile:
        profile=str(Path(os.environ['APPDATA'])/'Opera Software'/'Opera GX Stable')
    if profile:
        profile=str(Path(profile).expanduser().resolve())
        if not Path(profile).is_dir():raise SessionError('Profiilikansiota ei löytynyt. Tarkista valittu kansio.')
    jar=(extractor or extract_cookies_from_browser)(BROWSERS[browser],profile=profile or None,logger=QuietLogger())
    selected=YoutubeDLCookieJar()
    for cookie in jar:
        domain=cookie.domain.lstrip('.').lower()
        if domain!='youtube.com' and not domain.endswith('.youtube.com'):continue
        if not cookie.value or (cookie.expires not in (None,0) and cookie.is_expired()):continue
        if any(c in str(field) for field in (cookie.domain,cookie.path,cookie.name,cookie.value) for c in '\t\r\n'):continue
        value=copy.copy(cookie)
        if value.expires==0:value.expires=None
        selected.set_cookie(value)
    names={cookie.name for cookie in selected.get_cookies_for_url('https://www.youtube.com/')}
    if 'LOGIN_INFO' not in names or not names.intersection({'SAPISID','__Secure-1PAPISID','__Secure-3PAPISID'}):
        raise SessionError('Voimassa olevaa YouTube-istuntoa ei löytynyt. Kirjaudu YouTubeen valitussa selaimessa ja tarkista profiili. Selaimen salaus voi estää tuonnin; silloin käytä tiedostotuontia.')
    output=io.StringIO();selected.save(output)
    protected=MAGIC+crypt(output.getvalue().encode('utf-8'),True)
    destination=Path(destination);destination.parent.mkdir(parents=True,exist_ok=True)
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent,delete=False) as file:
            temporary=Path(file.name);file.write(protected)
        temporary.replace(destination)
    finally:
        if temporary:temporary.unlink(missing_ok=True)
    return len(selected)


def worker_main(config_file):
    try:
        data=json.loads(Path(config_file).read_text(encoding='utf-8'))
        count=import_session(data['browser'],data.get('profile',''),data['destination'])
        result={'ok':True,'count':count}
    except FileNotFoundError:
        result={'ok':False,'error':'Selaimen evästetietokantaa ei löytynyt. Tarkista selain ja profiilikansio.'}
    except PermissionError:
        result={'ok':False,'error':'Selaimen evästetietokanta on lukittu. Sulje selain itse ja kokeile uudelleen.'}
    except SessionError as error:
        result={'ok':False,'error':str(error)}
    except Exception:
        result={'ok':False,'error':'Istunnon tuonti epäonnistui. Selain tai Windowsin salaus voi estää evästeiden lukemisen. Kokeile selaimen sulkemista tai tiedostotuontia.'}
    print(json.dumps(result,ensure_ascii=False),flush=True)


if __name__=='__main__':
    import sys
    worker_main(sys.argv[1])
