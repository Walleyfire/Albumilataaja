"""Conservative iTunes genre lookup when Spotify supplies empty genres."""
import hashlib
import json
from pathlib import Path
import re
import tempfile
import threading
import time
import unicodedata
import requests
from music_files import clean_genres


def normalized(value):
    text=unicodedata.normalize('NFKD',str(value or '')).casefold()
    return ''.join(c for c in text if c.isalnum())


def matched_genres(song,results):
    title=normalized(song.name);artists=getattr(song,'artists',[]) or []
    if not title or not artists:return []
    artist=normalized(artists[0]);matches=[]
    duration=float(getattr(song,'duration',0) or 0)
    for item in results:
        if not isinstance(item,dict) or item.get('kind')!='song':continue
        if normalized(item.get('trackName'))!=title:continue
        credit=item.get('artistName') or ''
        credits=[normalized(credit),*[normalized(v) for v in re.split(r', | & | feat\. | featuring | with |; ',credit,flags=re.I)]]
        if not artist or artist not in credits:continue
        try:seconds=float(item.get('trackTimeMillis') or 0)/1000
        except (ValueError,TypeError):continue
        if duration and (not seconds or abs(seconds-duration)>max(4,duration*.03)):continue
        genres=clean_genres(item.get('primaryGenreName'))
        if genres:matches.append((normalized(item.get('collectionName'))==normalized(getattr(song,'album_name','')),genres))
    exact=[genres for album,genres in matches if album]
    choices=exact or [genres for album,genres in matches]
    # Prefer the same album; otherwise retain distinct catalog classifications
    # from matching recordings rather than choosing an arbitrary first result.
    return clean_genres([value for row in choices for value in row])


class GenreLookup:
    def __init__(self,cache_path=None,http=requests,clock=time.monotonic,sleep=time.sleep,wall=time.time):
        self.path=Path(cache_path) if cache_path else None;self.http=http
        self.clock=clock;self.sleep=sleep;self.wall=wall
        self.lock=threading.RLock();self.last_request=None;self.unavailable_until=0;self.cache={}
        if self.path:
            try:
                data=json.loads(self.path.read_text(encoding='utf-8'))
                if isinstance(data,dict):self.cache=data
            except (OSError,ValueError):pass

    def save(self):
        if not self.path:return
        temporary=None
        try:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            # Keep the cache bounded and use a unique file for concurrent apps.
            self.cache=dict(list(self.cache.items())[-2000:])
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,delete=False) as file:
                temporary=Path(file.name);json.dump(self.cache,file,ensure_ascii=False)
            temporary.replace(self.path)
        except OSError:pass
        finally:
            if temporary:
                try:temporary.unlink(missing_ok=True)
                except OSError:pass

    def resolve(self,song):
        supplied=clean_genres(getattr(song,'genres',None))
        if supplied:return supplied,'Spotify'
        artists=getattr(song,'artists',[]) or []
        if not getattr(song,'name','') or not artists:return [],'missing'
        identity=[song.name,artists,getattr(song,'album_name',''),getattr(song,'duration',0)]
        key=hashlib.sha256(json.dumps(identity,ensure_ascii=False).encode()).hexdigest()
        with self.lock:
            entry=self.cache.get(key)
            if isinstance(entry,dict):
                try:
                    genres=clean_genres(entry.get('genres'));age=self.wall()-float(entry['updated'])
                    if 0<=age<(30*86400 if genres else 86400):return genres,'iTunes' if genres else 'missing'
                except (KeyError,ValueError,TypeError):pass
            if self.wall()<self.unavailable_until:return [],'unavailable'
            try:
                genres=[]
                for country in ('FI','US'):
                    if self.last_request is not None:self.sleep(max(0,3.2-(self.clock()-self.last_request)))
                    self.last_request=self.clock()
                    with self.http.get('https://itunes.apple.com/search',params={'term':artists[0]+' '+song.name,'entity':'song','media':'music','country':country,'limit':25},headers={'User-Agent':'Albumilataaja (https://github.com/Walleyfire/Albumilataaja)'},timeout=(3,6)) as response:
                        response.raise_for_status();data=response.json()
                    if not isinstance(data,dict) or not isinstance(data.get('results'),list):raise ValueError('Invalid music search response')
                    genres=matched_genres(song,data['results'])
                    if genres:break
                self.cache[key]={'updated':self.wall(),'genres':genres};self.save()
                return genres,'iTunes' if genres else 'missing'
            except (requests.RequestException,ValueError,TypeError):
                self.unavailable_until=self.wall()+60
                return [],'unavailable'
