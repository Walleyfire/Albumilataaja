"""Readable music filenames and title, artist and optional genre tags."""
import os
import errno
from pathlib import Path
import re
import shutil
import tempfile
import threading
import time
from contextlib import contextmanager

PUBLISH_LOCK=threading.RLock()
PROMO=re.compile(r'(?i)\b(?:official\s+(?:(?:music|lyric)\s+)?(?:video|audio|visuali[sz]er)|official|(?:music|lyrics?)\s+video|visuali[sz]er|lyrics?|full\s*hd|hd|hq|[48]k|(?:720|1080|1440|2160)p|full)\b')
AUDIO_SUFFIXES={'.flac','.mp3','.m4a','.opus','.ogg','.wav','.aac','.wma','.aiff','.aif','.alac','.m4b','.ape'}


def clean_title(value):
    text=' '.join(str(value or '').split())
    def group(match):
        content=match.group(1) or match.group(2)
        # Remove presentation labels, preserving actual versions and remixes.
        remainder=PROMO.sub('',content)
        remainder=re.sub(r'(?i)\b(?:remastered|version|on|screen|video|audio)\b','',remainder)
        return '' if PROMO.search(content) and not re.sub(r'[\W_]+','',remainder) else match.group(0)
    text=re.sub(r'\(([^()]*)\)|\[([^\[\]]*)\]',group,text)
    text=re.sub(r'(?i)\s*[-–—|:]?\s*official\s+(?:(?:music|lyric)\s+)?(?:video|audio)\s*$','',text)
    return re.sub(r'\s+',' ',text).strip(' \t-|–—').strip('"') or 'Tuntematon kappale'


def clean_artist(value):
    text=' '.join(str(value or '').split())
    text=re.sub(r'(?i)\s*-\s*topic\s*$','',text)
    text=re.sub(r'(?i)VEVO$','',text)
    return text.strip()


def youtube_identity(info,fallback_artist='',fallback_title=''):
    title=info.get('track') or info.get('title') or fallback_title
    if info.get('id'):title=str(title).replace('['+str(info['id'])+']','')
    title=re.sub(r'^\d{1,3}\s*[-.]\s+','',str(title or ''))
    supplied=info.get('artists') or info.get('artist') or []
    artists=[clean_artist(value) for value in (supplied if isinstance(supplied,list) else [supplied]) if value]
    parts=re.split(r'\s+[-–—]\s+',title,maxsplit=1)
    prefix=clean_artist(parts[0]) if len(parts)==2 else ''
    if len(parts)==2 and (not info.get('track') or prefix.casefold()==', '.join(artists).casefold()):
        if prefix:
            if not artists:artists=[prefix]
            elif not any(prefix.casefold()==artist.casefold() for artist in artists) and not all(artist.casefold() in prefix.casefold() for artist in artists):artists=[prefix,*artists]
            title=parts[1]
    if not artists:artists=[clean_artist(fallback_artist or info.get('uploader') or info.get('channel')) or 'Tuntematon artisti']
    return clean_title(title),artists


def spotify_identity(song):
    return clean_title(song.name),[' '.join(str(value).split()) for value in (song.artists or []) if value] or ['Tuntematon artisti']


def clean_genres(values):
    if isinstance(values,str):values=[values]
    if not isinstance(values,(list,tuple)):return []
    genres=[];seen=set()
    for value in values:
        if not isinstance(value,str):continue
        value=' '.join(value.split())
        if value and value.casefold() not in seen:
            genres.append(value);seen.add(value.casefold())
    return genres


def youtube_genres(info):
    # Video categories (e.g. "Music") and hashtags are not music genres.
    return clean_genres(info.get('genres')) or clean_genres(info.get('genre'))


def music_genres(values,title='',album=''):
    genres=clean_genres(values)
    title=str(title or '');album=str(album or '')
    christmas=re.compile(r'(?i)\b(?:christmas\w*|xmas\w*|joulu\w*|no[eë]l|navidad|weihnacht\w*)\b')
    base=re.sub(r'\([^)]*\)|\[[^]]*\]','',title)
    key=''.join(c for c in base.casefold() if c.isalnum())
    carols={'jinglebells','silentnight','stillenacht','letitsnow','letitsnowletitsnowletitsnow',
            'deckthehalls','thelittledrummerboy','littledrummerboy','heitonttuukothyppikää',
            'heinillähärkienkaukalon','enetsivaltaaloistoa'}
    if any(christmas.search(value) for value in [title,album,*genres]) or key in carols:
        return clean_genres(['Joulumusiikki',*genres])
    return genres


def write_music_tags(path,title,artists,genres=None):
    from mutagen import File
    from mutagen.id3 import ID3,TIT2,TPE1,TCON
    from mutagen.flac import FLAC
    from mutagen.mp4 import MP4
    audio=File(path)
    if audio is None:raise ValueError('Äänitiedostoa ei voitu avata metatietojen siistimistä varten.')
    if audio.tags is None:audio.add_tags()
    audio.tags.clear()
    genres=clean_genres(genres)
    if isinstance(audio.tags,ID3):
        audio.tags.add(TIT2(encoding=3,text=title));audio.tags.add(TPE1(encoding=3,text=artists))
        if genres:audio.tags.add(TCON(encoding=3,text=genres))
    elif isinstance(audio,MP4):
        audio.tags['\xa9nam']=[title];audio.tags['\xa9ART']=artists
        if genres:audio.tags['\xa9gen']=genres
    else:
        audio.tags['title']=[title];audio.tags['artist']=artists
        if genres:audio.tags['genre']=genres
    if isinstance(audio,FLAC):audio.clear_pictures()
    audio.save()


def filename_base(artist,title,limit=170):
    text=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',artist+' - '+title).strip(' .')
    return text[:limit].rstrip(' .') or 'Tuntematon artisti - Tuntematon kappale'


@contextmanager
def batch_lock(root):
    # A process lock also protects a folder shared by two app instances.
    with (root/'.albumilataaja-folders.lock').open('a+b') as lock:
        if os.name=='nt':
            import msvcrt
            if lock.seek(0,2)==0:lock.write(b'\0');lock.flush()
            while True:
                lock.seek(0)
                try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1);break
                except OSError as error:
                    if error.errno not in (errno.EACCES,errno.EAGAIN,errno.EDEADLK):raise
                    time.sleep(.1)
            try:yield
            finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            fcntl.flock(lock,fcntl.LOCK_EX)
            try:yield
            finally:fcntl.flock(lock,fcntl.LOCK_UN)


def batch_folder(root,size):
    number=1
    while True:
        folder=root/f'{number:03d}'
        if folder.is_symlink() or folder.is_junction() or (folder.exists() and not folder.is_dir()):
            number+=1;continue
        count=sum(1 for path in folder.iterdir() if path.is_file() and path.suffix.lower() in AUDIO_SUFFIXES) if folder.exists() else 0
        if count<size:return folder
        number+=1


def genre_folder_name(genres):
    values=clean_genres(genres)
    name=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',values[0] if values else '').strip(' .')[:80].rstrip(' .')
    if not name:return 'Tuntematon genre'
    if name.upper().split('.')[0] in {'CON','PRN','AUX','NUL',*('COM'+str(i) for i in range(1,10)),*('LPT'+str(i) for i in range(1,10))}:name='_'+name
    return name


def publish_music(source,folder,title,artists,genres=None,batch_size=None,genre_folders=False,album=''):
    """Tag privately, then publish a complete file without replacing existing music."""
    source=Path(source);folder=Path(folder).resolve();folder.mkdir(parents=True,exist_ok=True)
    if genre_folders and batch_size is None:batch_size=50
    if batch_size is not None and batch_size!=50:raise ValueError('Kansioon voi ryhmitellä 50 kappaletta.')
    genres=music_genres(genres,title,album)
    write_music_tags(source,title,artists,genres)
    if batch_size:
        # Hold the lock through final publication: concurrent files must not
        # all observe the same last free place in a numbered folder.
        with PUBLISH_LOCK:
            if genre_folders:
                candidate=folder/genre_folder_name(genres)
                if candidate.is_symlink() or candidate.is_junction() or candidate.resolve().parent!=folder:raise ValueError('Genrekansio ei saa olla linkki toiseen kansioon.')
                folder=candidate;folder.mkdir(parents=True,exist_ok=True)
            with batch_lock(folder):return publish_tagged(source,batch_folder(folder,batch_size),title,artists)
    return publish_tagged(source,folder,title,artists)


def publish_tagged(source,folder,title,artists):
    folder.mkdir(parents=True,exist_ok=True)
    base=filename_base(', '.join(artists),title)
    with tempfile.NamedTemporaryFile(prefix='.albumilataaja-',suffix='.part',dir=folder,delete=False) as output:
        temporary=Path(output.name)
    try:
        try:os.replace(source,temporary)
        except OSError as error:
            if error.errno!=errno.EXDEV and getattr(error,'winerror',None)!=17:raise
            shutil.copyfile(source,temporary);source.unlink()
        with PUBLISH_LOCK:
            number=1
            while True:
                suffix='' if number==1 else f' ({number})'
                target=folder/(base[:170-len(suffix)]+suffix+source.suffix.lower())
                if target.exists():number+=1;continue
                try:
                    if os.name=='nt':os.rename(temporary,target)
                    else:os.link(temporary,target);temporary.unlink()
                    return target
                except FileExistsError:number+=1
    finally:temporary.unlink(missing_ok=True)
