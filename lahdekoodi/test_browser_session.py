"""Synthetic profiles only: never inspect a user's browser for tests."""
import base64
from contextlib import redirect_stdout,closing
from hashlib import sha256
from http.cookiejar import Cookie
import io
import json
import os
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
from yt_dlp.cookies import YoutubeDLCookieJar
import browser_session as session


def cookie(name,value='synthetic-youtube-value',domain='.youtube.com',expires=None):
    return Cookie(0,name,value,None,False,domain,True,domain.startswith('.'),'/',True,True,expires,False,None,None,{})


def opera_profile(root):
    """Make a separate synthetic Opera v10 database with a DPAPI-protected AES key."""
    from Cryptodome.Cipher import AES
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    key=os.urandom(32)
    (root/'Local State').write_text(json.dumps({'os_crypt':{'encrypted_key':base64.b64encode(b'DPAPI'+session.crypt(key,True)).decode()}}))
    database=root/'Cookies'
    with closing(sqlite3.connect(database)) as db,db:
        db.execute('CREATE TABLE meta (key TEXT, value TEXT)');db.execute("INSERT INTO meta VALUES ('version','24')")
        db.execute('CREATE TABLE cookies (host_key TEXT,name TEXT,value TEXT,encrypted_value BLOB,path TEXT,expires_utc INTEGER,is_secure INTEGER)')
        for domain,name,value in [('.youtube.com','LOGIN_INFO','synthetic-login'),('.youtube.com','SAPISID','synthetic-sapisid'),('.example.com','unrelated','synthetic-unrelated-secret')]:
            nonce=os.urandom(12);cipher=AES.new(key,AES.MODE_GCM,nonce=nonce)
            encrypted,tag=cipher.encrypt_and_digest(sha256(domain.encode()).digest()+value.encode())
            db.execute('INSERT INTO cookies VALUES (?,?,?,?,?,?,?)',(domain,name,'',b'v10'+nonce+encrypted+tag,'/',0,1))
    return database


@unittest.skipUnless(os.name=='nt','Windows DPAPI import')
class BrowserSessionTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.root=Path(self.temporary.name).resolve();self.addCleanup(self.temporary.cleanup)
        self.destination=self.root/'session.dpapi'
    def jar(self):
        jar=YoutubeDLCookieJar()
        for value in [cookie('LOGIN_INFO'),cookie('SAPISID'),cookie('other',domain='.example.com'),cookie('evil',domain='.youtube.com.evil.example'),cookie('expired',expires=1),cookie('bad','value\nline')]:jar.set_cookie(value)
        return jar
    def test_only_youtube_persisted_encrypted_and_materialized_without_mutating_source(self):
        jar=self.jar();extract=Mock(return_value=jar)
        count=session.import_session('Opera','',self.destination,extract)
        self.assertEqual(count,2);self.assertEqual(len(jar),6)
        extract.assert_called_once_with('opera',profile=None,logger=unittest.mock.ANY)
        protected=self.destination.read_bytes();self.assertNotIn(b'synthetic-youtube-value',protected)
        output=self.root/'cookies.txt';session.materialize_session(self.destination,output)
        text=output.read_text();self.assertIn('LOGIN_INFO',text);self.assertIn('SAPISID',text)
        for forbidden in ('example.com','expired','value\nline'):self.assertNotIn(forbidden,text)
        self.assertEqual(protected,self.destination.read_bytes())
    def test_failed_import_preserves_previous_store(self):
        self.destination.write_bytes(b'old-store')
        with self.assertRaises(session.SessionError):session.import_session('Opera','',self.destination,Mock(return_value=YoutubeDLCookieJar()))
        self.assertEqual(self.destination.read_bytes(),b'old-store')
        with patch.object(session,'crypt',side_effect=session.SessionError('encryption failed')):
            with self.assertRaises(session.SessionError):session.import_session('Opera','',self.destination,Mock(return_value=self.jar()))
        self.assertEqual(self.destination.read_bytes(),b'old-store')
    def test_real_opera_extractor_with_synthetic_encrypted_database(self):
        profile=self.root/'synthetic-opera';database=opera_profile(profile)
        before=database.read_bytes();mtime=database.stat().st_mtime_ns
        self.assertEqual(session.import_session('Opera',str(profile),self.destination),2)
        self.assertEqual(before,database.read_bytes());self.assertEqual(mtime,database.stat().st_mtime_ns)
        output=self.root/'cookies.txt';session.materialize_session(self.destination,output)
        self.assertIn('synthetic-login',output.read_text());self.assertNotIn('synthetic-unrelated-secret',output.read_text())
    def test_firefox_extractor_with_synthetic_database(self):
        profile=self.root/'synthetic-firefox';profile.mkdir();database=profile/'cookies.sqlite'
        with closing(sqlite3.connect(database)) as db,db:
            db.execute('CREATE TABLE moz_cookies (host TEXT,name TEXT,value TEXT,path TEXT,expiry INTEGER,isSecure INTEGER)')
            for name in ('LOGIN_INFO','SAPISID'):db.execute('INSERT INTO moz_cookies VALUES (?,?,?,?,?,?)',('.youtube.com',name,'synthetic-value','/',0,1))
        before=database.read_bytes()
        self.assertEqual(session.import_session('Firefox',str(profile),self.destination),2)
        self.assertEqual(before,database.read_bytes())
    def test_bad_store_and_missing_profile_do_not_fall_back_to_default_browser(self):
        self.destination.write_bytes(session.MAGIC+b'broken')
        with self.assertRaises(session.SessionError):session.materialize_session(self.destination,self.root/'plain')
        self.assertFalse((self.root/'plain').exists())
        extractor=Mock()
        with self.assertRaises(session.SessionError):session.import_session('Opera',str(self.root/'missing'),self.destination,extractor)
        extractor.assert_not_called()
    def test_worker_failure_does_not_disclose_raw_extractor_errors(self):
        config=self.root/'config.json';config.write_text(json.dumps({'browser':'Opera','destination':str(self.destination)}))
        output=io.StringIO()
        with patch.object(session,'import_session',side_effect=ValueError('synthetic-secret')),redirect_stdout(output):session.worker_main(config)
        result=json.loads(output.getvalue());self.assertFalse(result['ok']);self.assertNotIn('synthetic-secret',output.getvalue())
    def test_import_event_selects_session_and_enables_existing_resume(self):
        import app
        target=SimpleNamespace(cleanup_session=Mock(),cookie_file=SimpleNamespace(set=Mock()),save_settings=Mock(),refresh_cookie_label=Mock(),paused_download={'items':[]},status=SimpleNamespace(set=Mock()))
        app.App.browser_imported(target,'Opera')
        self.assertTrue(target.resume_cookie_selected);self.assertEqual(target.session_browser,'Opera')
        target.cookie_file.set.assert_called_once_with(str(app.IMPORTED_SESSION))
        self.assertIn('Jatka jonoa',target.status.set.call_args.args[0])


if __name__=='__main__':unittest.main()
