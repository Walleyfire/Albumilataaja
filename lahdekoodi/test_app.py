import tempfile
import unittest
from pathlib import Path
import app
import hashlib
import threading
from types import SimpleNamespace
from unittest.mock import patch, Mock

class AppTests(unittest.TestCase):
    def test_genre_fifty_file_layout_enables_both_spotify_options_without_album_subfolders(self):
        root=Path(tempfile.gettempdir())/'Music';url='https://open.spotify.com/album/123'
        self.assertEqual(app.download_folder(root,'Artist','Album',2026,app.GENRE_BATCH_LAYOUT),root)
        args=app.spot_command(url,root,'flac',app.GENRE_BATCH_LAYOUT)
        self.assertIn('--albumilataaja-folders-of-50',args)
        self.assertIn('--albumilataaja-genre-folders',args)
        self.assertEqual(Path(args[args.index('--output')+1]).parent,root)
        self.assertNotIn('--albumilataaja-genre-folders',app.spot_command(url,root,'flac',app.BATCH_LAYOUT))
    def test_fifty_file_layout_targets_root_and_enables_spotify_worker_grouping(self):
        root=Path(tempfile.gettempdir())/'Music';url='https://open.spotify.com/album/123'
        self.assertEqual(app.download_folder(root,'Artist','Album',2026,app.BATCH_LAYOUT),root)
        args=app.spot_command(url,root,'flac',app.BATCH_LAYOUT)
        self.assertIn('--albumilataaja-folders-of-50',args)
        self.assertEqual(Path(args[args.index('--output')+1]).parent,root)
        self.assertNotIn('--albumilataaja-folders-of-50',app.spot_command(url,root,'flac',app.FLAT_LAYOUT))
    def test_flat_youtube_download_targets_selected_folder(self):
        root=Path(tempfile.gettempdir())/'Music'
        folder=app.download_folder(root,'Artist','Album',1987,app.FLAT_LAYOUT)
        self.assertEqual(folder,root)
        args=app.command('https://youtu.be/example',folder,'flac')
        self.assertEqual(args[args.index('-P')+1],str(root))
        self.assertNotIn('/',args[args.index('-o')+1])
        self.assertNotIn('%(id)s',args[args.index('-o')+1])
        self.assertNotIn('playlist_index',args[args.index('-o')+1])
        self.assertEqual(app.download_folder(root,'Artist','Album',1987,'Albumi, Vuosi'),root/'Artist'/'Album, 1987')
        self.assertEqual(app.download_folder(root,'Artist','Album',1987,'Vuosi - Albumi'),root/'Artist'/'1987 - Album')
    def test_flat_spotify_names_do_not_create_subfolders_or_share_nested_archive(self):
        root=Path(tempfile.gettempdir())/'Music'
        url='https://open.spotify.com/album/123'
        flat=app.spot_command(url,root,'flac',app.FLAT_LAYOUT)
        nested=app.spot_command(url,root,'flac','Albumi, Vuosi')
        template=Path(flat[flat.index('--output')+1])
        self.assertEqual(template.parent,root)
        self.assertIn('{artists}',template.name)
        self.assertNotIn('{track-id}',template.name)
        self.assertNotIn('{track-number}',template.name)
        self.assertNotEqual(flat[flat.index('--archive')+1],nested[nested.index('--archive')+1])
        self.assertNotEqual(flat[flat.index('--archive')+1],app.spot_command(url,root,'opus',app.FLAT_LAYOUT)[flat.index('--archive')+1])
    def test_multiple_links_keep_order_skip_blanks_and_exact_duplicates(self):
        first='https://youtu.be/first'
        second='https://www.youtube.com/playlist?list=second'
        value=f'  {first}  \r\n\n{second}\r\n{first}\n'
        self.assertEqual(app.download_links(value,app.youtube_url),[first,second])
        target=SimpleNamespace(busy=False,source=SimpleNamespace(get=lambda:'YouTube'),direct=SimpleNamespace(get=lambda:value),start_download=Mock())
        app.App.download_link(target)
        target.start_download.assert_called_once_with([{'url':first},{'url':second}],None)
    def test_invalid_link_rejects_whole_batch_before_downloading(self):
        target=SimpleNamespace(busy=False,source=SimpleNamespace(get=lambda:'YouTube'),direct=SimpleNamespace(get=lambda:'https://youtu.be/first\n\nhttps://evil.test/video'),start_download=Mock())
        with patch.object(app.messagebox,'showerror') as error:
            app.App.download_link(target)
            self.assertIn('Rivi 3',error.call_args.args[1])
        target.start_download.assert_not_called()
        for value in ['\n  \n','https://youtu.be/one https://youtu.be/two']:
            with self.assertRaises(ValueError): app.download_links(value,app.youtube_url)
    def test_multi_link_validation_uses_selected_service(self):
        links=['https://open.spotify.com/track/123','https://open.spotify.com/album/456']
        self.assertEqual(app.download_links('\n'.join(links),app.spotify_url),links)
        with self.assertRaises(ValueError): app.download_links(links[0],app.youtube_url)
        with self.assertRaises(ValueError): app.download_links('https://youtu.be/123',app.spotify_url)
    def test_spotdl_error_is_failure_even_when_engine_exits_zero(self):
        process=SimpleNamespace(stdout=iter(['AudioProviderError: Äänenlataaja palautti virheellisen vastauksen.\n']),wait=lambda:0)
        target=SimpleNamespace(cancel=threading.Event(),emit=lambda *args:None)
        with patch.object(app.subprocess,'Popen',return_value=process):
            self.assertEqual(app.App.execute(target,['spotdl.exe']),0)
        self.assertTrue(target.download_errors)
    def test_album_folders_and_order(self):
        self.assertEqual(app.album_folder('Albumi','2026-11-10'),'2026 - Albumi')
        self.assertEqual(app.album_folder('Albumi',None),'Albumi')
        self.assertEqual(app.album_folder('Albumi','2026','Albumi, Vuosi'),'Albumi, 2026')
        data=[{'title':'Old','year':1999},{'title':'Unknown'},{'title':'New','year':'2026'}]
        self.assertEqual([a['title'] for a in app.newest_first(data)],['New','Old','Unknown'])
    def test_output_stays_below_destination(self):
        for value in ['../../elsewhere','CON','a/b\\c','NUL.txt','..','album: name']:
            name=app.safe_name(value)
            self.assertNotIn('/',name); self.assertNotIn('\\',name)
            self.assertTrue(name); self.assertNotEqual(name,'..')
        self.assertEqual(app.safe_name('CON'),'_CON')

    def test_external_and_option_injection_rejected(self):
        for value in ['--exec=calc','file:///tmp/a','https://youtube.com.evil.test/watch?v=x','http://youtube.com/watch?v=x']:
            with self.assertRaises(ValueError): app.youtube_url(value)
        for value in ['https://open.spotify.com.evil.test/artist/123','--user-auth','https://open.spotify.com/user/123']:
            with self.assertRaises(ValueError): app.spotify_url(value)
        app.spotify_url('https://open.spotify.com/intl-fi/artist/123?si=test')

    def test_versions_are_numeric(self):
        self.assertGreater(app.version_tuple('v1.10.0'),app.version_tuple('1.9.0'))
        with self.assertRaises(ValueError): app.version_tuple('v1.0.0/../../evil')

    def test_format_archives_are_separate(self):
        root=Path(tempfile.gettempdir())/'artist name'/'album name'
        url='https://www.youtube.com/watch?v=123'
        one=app.command(url,root,'flac'); two=app.command(url,root,'opus')
        self.assertNotEqual(one[one.index('--download-archive')+1],two[two.index('--download-archive')+1])
        self.assertEqual(one[-2:],[ '--',url])
        self.assertEqual(one[one.index('-P')+1],str(root))
        spotify=app.spot_command('https://open.spotify.com/artist/123',root,'flac')
        self.assertIn('--headless',spotify); self.assertIn('{album}',spotify[spotify.index('--output')+1])

    def test_update_integrity_before_install(self):
        payload=b'installer test bytes'
        prefix='https://github.com/'+app.REPOSITORY+'/releases/download/v1.1.0/'
        release={'tag_name':'v1.1.0','assets':[{'name':name,'browser_download_url':prefix+name} for name in ['Albumilataaja-Setup.exe','SHA256SUMS.txt']]}
        class Response:
            def __init__(self,text=''): self.text=text
            def raise_for_status(self): pass
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def iter_content(self,size): yield payload
        fake=SimpleNamespace(busy=False,cancel=threading.Event(),emit=lambda *args:None,run_job=lambda fn:fn())
        for valid in [True,False]:
            with tempfile.TemporaryDirectory() as tmp:
                digest=hashlib.sha256(payload).hexdigest() if valid else '0'*64
                responses=[Response(digest+'  Albumilataaja-Setup.exe'),Response()]
                with patch.object(app.messagebox,'askyesno',return_value=True),patch.object(app.requests,'get',side_effect=responses),patch.object(app.tempfile,'mkdtemp',return_value=tmp),patch.object(app.subprocess,'Popen') as launch:
                    if valid:
                        app.App.offer_update(fake,release)
                        launch.assert_called_once()
                        args=launch.call_args.args[0]
                        self.assertEqual(Path(args[0]).read_bytes(),payload)
                        self.assertIn('/UPDATEAPP=1',args)
                        self.assertEqual(launch.call_args.kwargs['env']['PYINSTALLER_RESET_ENVIRONMENT'],'1')
                    else:
                        with self.assertRaises(ValueError): app.App.offer_update(fake,release)
                        launch.assert_not_called()
                        self.assertFalse((Path(tmp)/'Albumilataaja-Setup.exe').exists())

    def test_update_can_be_declined(self):
        fake=SimpleNamespace(busy=False)
        with patch.object(app.messagebox,'askyesno',return_value=False),patch.object(app.requests,'get') as network,patch.object(app.subprocess,'Popen') as launch:
            app.App.offer_update(fake,{'tag_name':'v9.0.0'})
            network.assert_not_called(); launch.assert_not_called()

if __name__=='__main__': unittest.main()
