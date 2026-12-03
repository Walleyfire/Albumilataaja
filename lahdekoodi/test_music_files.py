from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
import wave
import subprocess
import sys
from unittest.mock import patch
from music_files import youtube_identity,youtube_genres,clean_genres,clean_title,publish_music,genre_folder_name,music_genres
from youtube_parallel import finalize_download
import json
import app
from mutagen.wave import WAVE
from mutagen.id3 import TIT2,TPE1,TXXX,TALB


class MusicFileTests(unittest.TestCase):
    def test_christmas_genre_has_priority_without_removing_original_genres(self):
        for title,album,genres in [('Last Christmas','Greatest Hits',['Pop']),('Joulumaa','Album',['Pop']),('Song','Christmas Classics',['Rock']),('Song','Album',['Christmas: Pop']),('Silent Night (Live)','Album',['Classical'])]:
            classified=music_genres(genres,title,album)
            self.assertEqual(classified[0],'Joulumusiikki')
            self.assertTrue(all(genre in classified for genre in genres))
            self.assertEqual(music_genres(classified,title,album),classified)
        self.assertEqual(music_genres(['Rock'],'Holiday','Ordinary Album'),['Rock'])
        self.assertEqual(music_genres(['Holiday'],'Song','Ordinary Album'),['Holiday'])
        self.assertEqual(music_genres(['Pop'],'December','Ordinary Album'),['Pop'])
    def test_christmas_music_has_its_own_numbered_folder_and_tag(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();source=root/'input.wav';self.audio(source)
            file=publish_music(source,root/'music','Last Christmas',['Artist'],['Pop'],genre_folders=True)
            self.assertEqual(file.parent,root/'music'/'Joulumusiikki'/'001')
            self.assertEqual(WAVE(file).tags['TCON'].text,['Joulumusiikki','Pop'])
    def test_youtube_christmas_uses_actual_album_metadata_instead_of_playlist_name(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();stage=root/'stage';stage.mkdir()
            for video,album,expected in [('A'*11,'Christmas Classics','Joulumusiikki'),('B'*11,None,'Pop')]:
                source=stage/(video+'.wav');self.audio(source)
                (stage/(video+'.info.json')).write_text(json.dumps({'title':'Artist - Song','genre':'Pop','album':album}))
                command=app.command('https://youtu.be/'+video,root/'music','wav')
                target=finalize_download(stage,{'id':video,'command':command,'genre_folders':True,'album':'Christmas Playlist'},str(source))
                self.assertEqual(Path(target).parent,root/'music'/expected/'001')
    def test_genre_folders_have_independent_fifty_file_limits_and_preserve_multiple_genres(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();jobs=[]
            for number in range(104):
                source=root/(str(number)+'.wav');self.audio(source)
                genres=['Rock','Alternative Rock'] if number<52 else (['Pop'] if number<103 else [])
                jobs.append((source,genres))
            with ThreadPoolExecutor(max_workers=20) as pool:
                files=list(pool.map(lambda item:publish_music(item[0],root/'music','Song '+item[0].stem,['Artist'],item[1],genre_folders=True),jobs))
            expected={'Rock':{'001':50,'002':2},'Pop':{'001':50,'002':1},'Tuntematon genre':{'001':1}}
            for genre,folders in expected.items():
                self.assertEqual({folder.name:len(list(folder.glob('*.wav'))) for folder in (root/'music'/genre).iterdir() if folder.is_dir()},folders)
            self.assertEqual(len(set(files)),104)
            self.assertEqual(WAVE(files[0]).tags['TCON'].text,['Rock','Alternative Rock'])
            self.assertEqual(files[0].parent.parent.name,'Rock')
            self.assertNotIn('TCON',WAVE(files[-1]).tags)
    def test_genre_folder_names_are_safe_without_changing_the_genre_tag(self):
        self.assertEqual(genre_folder_name(['R&B/Soul']),'R&B_Soul')
        self.assertEqual(genre_folder_name([]),'Tuntematon genre')
        self.assertEqual(genre_folder_name(['CON']),'_CON')
        for value in ['../../Rock','C:\\elsewhere','..','A/B','Rock: Pop','NUL','COM1']:
            name=genre_folder_name([value]);self.assertEqual(Path(name).name,name)
            self.assertNotIn('/',name);self.assertNotIn('\\',name);self.assertNotIn(name,['.','..',''])
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();source=root/'input.wav';self.audio(source)
            file=publish_music(source,root/'music','Song',['Artist'],['R&B/Soul'],genre_folders=True)
            self.assertEqual(file.parent,root/'music'/'R&B_Soul'/'001')
            self.assertEqual(WAVE(file).tags['TCON'].text,['R&B/Soul'])
    def test_numbered_folders_have_at_most_fifty_files_under_twenty_parallel_downloads(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();sources=[]
            for number in range(105):
                source=root/(str(number)+'.wav');self.audio(source);sources.append(source)
            with ThreadPoolExecutor(max_workers=20) as pool:
                files=list(pool.map(lambda source:publish_music(source,root/'music','Song '+source.stem,['Artist'],['Rock'],batch_size=50),sources))
            self.assertEqual({folder.name:len(list(folder.glob('*.wav'))) for folder in (root/'music').iterdir() if folder.is_dir()},{'001':50,'002':50,'003':5})
            self.assertEqual(len(set(files)),105)
            self.assertTrue(all(WAVE(file).tags['TCON'].text==['Rock'] for file in files))
    def test_next_queue_fills_partial_folder_and_preserves_existing_music(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();folder=root/'music'/'001';folder.mkdir(parents=True)
            for number in range(48):(folder/(str(number)+'.MP3')).write_bytes(b'existing music')
            old=folder/'Artist - Song.wav';old.write_bytes(b'original user file')
            (folder/'cover.jpg').write_bytes(b'not music')
            source=root/'a.wav';self.audio(source)
            first=publish_music(source,root/'music','Song',['Artist'],batch_size=50)
            self.assertEqual(first,folder/'Artist - Song (2).wav')
            source=root/'b.wav';self.audio(source)
            second=publish_music(source,root/'music','Song',['Artist'],batch_size=50)
            self.assertEqual(second,root/'music'/'002'/'Artist - Song.wav')
            self.assertEqual(old.read_bytes(),b'original user file')
    def test_fifty_file_limit_is_shared_across_worker_processes(self):
        for mode in ('plain','genre'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as directory:
                root=Path(directory).resolve();fixture=root/'fixture.wav';self.audio(fixture)
                script="""import sys,shutil
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from music_files import publish_music
root=Path(sys.argv[2]);number=sys.argv[3]
for i in range(18):
 source=root/(number+'-'+str(i)+'.wav');shutil.copyfile(root/'fixture.wav',source)
 publish_music(source,root/'music','Song '+number+' '+str(i),['Artist'],['Rock'],batch_size=50,genre_folders=sys.argv[4]=='genre')
"""
                processes=[subprocess.Popen([sys.executable,'-c',script,str(Path(__file__).parent),str(root),str(number),mode],stdout=subprocess.PIPE,stderr=subprocess.PIPE) for number in range(3)]
                for process in processes:
                    out,error=process.communicate(timeout=30);self.assertEqual(process.returncode,0,error.decode(errors='replace'))
                destination=root/'music'/'Rock' if mode=='genre' else root/'music'
                self.assertEqual(len(list((destination/'001').glob('*.wav'))),50)
                self.assertEqual(len(list((destination/'002').glob('*.wav'))),4)
    def test_genres_are_normalized_and_video_categories_are_not_used(self):
        self.assertEqual(clean_genres([' Rock ','rock','Alternative  Rock','',None,42]),['Rock','Alternative Rock'])
        self.assertEqual(clean_genres('R&B/Soul'),['R&B/Soul'])
        self.assertEqual(youtube_genres({'categories':['Music'],'tags':['metal'],'description':'#rock'}),[])
        self.assertEqual(youtube_genres({'genre':'Rock','categories':['Music']}),['Rock'])
        self.assertEqual(youtube_genres({'genres':['Pop','Dance'],'genre':'Music'}),['Pop','Dance'])
    def test_new_file_keeps_only_title_artist_and_available_genres(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();source=root/'input.wav';self.audio(source)
            published=publish_music(source,root/'music','Song',['Artist'],['Rock','rock',' Alternative Rock '])
            self.assertEqual(published.name,'Artist - Song.wav')
            tags=WAVE(published).tags
            self.assertEqual(set(tags.keys()),{'TIT2','TPE1','TCON'})
            self.assertEqual(tags['TCON'].text,['Rock','Alternative Rock'])
    def test_youtube_finalization_reads_genre_from_track_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();stage=root/'stage';stage.mkdir();source=stage/'AAAAAAAAAAA.wav';self.audio(source)
            (stage/'AAAAAAAAAAA.info.json').write_text(json.dumps({'title':'Artist - Song','genre':'Electronic'}))
            command=app.command('https://youtu.be/AAAAAAAAAAA',root/'music','wav')
            target=finalize_download(stage,{'id':'AAAAAAAAAAA','command':command},str(source))
            self.assertEqual(WAVE(target).tags['TCON'].text,['Electronic'])
    def audio(self,path):
        with wave.open(str(path),'wb') as audio:
            audio.setnchannels(1);audio.setsampwidth(2);audio.setframerate(8000);audio.writeframes(b'\x00\x00'*800)
        data=WAVE(path);data.add_tags()
        data.tags.add(TIT2(encoding=3,text='01 - dirty title [AAAAAAAAAAA]'))
        data.tags.add(TPE1(encoding=3,text='Publisher channel'))
        data.tags.add(TXXX(encoding=3,desc='SOURCE',text='https://youtube.com/watch?v=AAAAAAAAAAA'))
        data.tags.add(TALB(encoding=3,text='Unwanted album'));data.save()
    def test_title_and_artist_are_separated_from_video_title_not_publisher(self):
        title,artists=youtube_identity({'title':'Ava Max - Ghost (Official Audio)','uploader':'Future House Music'})
        self.assertEqual(title,'Ghost');self.assertEqual(artists,['Ava Max'])
        title,artists=youtube_identity({'title':"Avicii - Levels (Skrillex Remix) [FULL]",'uploader':'Skrillex'})
        self.assertEqual(title,'Levels (Skrillex Remix)');self.assertEqual(artists,['Avicii'])
        self.assertEqual(youtube_identity({'track':'Alan Walker - Faded','artist':'Alan Walker'})[0],'Faded')
        self.assertEqual(youtube_identity({'id':'AAAAAAAAAAA','title':'01 - Alan Walker - Faded [AAAAAAAAAAA] (Official Video)'})[0],'Faded')
        self.assertEqual(youtube_identity({'title':'Clean Bandit - Rather Be','artists':['Clean Bandit','Jess Glynne']})[1],['Clean Bandit','Jess Glynne'])
    def test_only_presentation_labels_are_removed(self):
        self.assertEqual(clean_title('Faded (Official Music Video) [HD]'),'Faded')
        self.assertEqual(clean_title('Ghost [Official] [1080p]'),'Ghost')
        self.assertEqual(clean_title('Bulletproof (Official Music Video Remastered)'),'Bulletproof')
        self.assertEqual(clean_title('Song (Radio Edit) [Live at Wembley]'),'Song (Radio Edit) [Live at Wembley]')
        self.assertEqual(clean_title('Song (2011 Remaster)'),'Song (2011 Remaster)')
    def test_new_file_has_readable_name_and_only_title_artist_tags(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();source=root/'input.wav';self.audio(source)
            published=publish_music(source,root/'music','Faded',['Alan Walker'])
            self.assertEqual(published.name,'Alan Walker - Faded.wav')
            tags=WAVE(published).tags
            self.assertEqual(set(tags.keys()),{'TIT2','TPE1'})
            self.assertEqual(tags['TIT2'].text,['Faded']);self.assertEqual(tags['TPE1'].text,['Alan Walker'])
            self.assertFalse(list((root/'music').glob('*.part')))
    def test_concurrent_same_names_never_replace_existing_or_each_other(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();folder=root/'music';folder.mkdir()
            existing=folder/'Artist - Song.wav';existing.write_bytes(b'original user file')
            sources=[]
            for number in range(5):
                source=root/(str(number)+'.wav');self.audio(source);sources.append(source)
            with ThreadPoolExecutor(max_workers=5) as pool:
                paths=list(pool.map(lambda source:publish_music(source,folder,'Song',['Artist']),sources))
            self.assertEqual(len(set(paths)),5)
            self.assertEqual(existing.read_bytes(),b'original user file')
            self.assertEqual({path.name for path in paths},{f'Artist - Song ({number}).wav' for number in range(2,7)})
    def test_tagging_failure_publishes_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();source=root/'input.wav';self.audio(source)
            with patch('music_files.write_music_tags',side_effect=ValueError('tagging failed')):
                with self.assertRaises(ValueError):publish_music(source,root/'music','Song',['Artist'],batch_size=50)
            self.assertFalse(list((root/'music').iterdir()))


if __name__=='__main__':unittest.main()
