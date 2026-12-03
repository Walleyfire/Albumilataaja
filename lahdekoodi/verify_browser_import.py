"""Verify frozen helper with an artificial Opera profile, never a real profile."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from browser_session import materialize_session
from test_browser_session import opera_profile


def verify(worker):
    with tempfile.TemporaryDirectory(prefix='Albumilataaja-test-browser-') as folder:
        root=Path(folder).resolve();profile=root/'synthetic-opera';database=opera_profile(profile)
        original=database.read_bytes();store=root/'session.dpapi';config=root/'config.json'
        config.write_text(json.dumps({'browser':'Opera','profile':str(profile),'destination':str(store)}),encoding='utf-8')
        result=subprocess.run([str(worker),'--import-browser-session',str(config)],capture_output=True,text=True,encoding='utf-8',timeout=120)
        assert result.returncode==0,'Frozen import process failed'
        data=json.loads(result.stdout);assert data.get('ok') and data.get('count')==2,'Frozen synthetic import failed'
        assert database.read_bytes()==original,'Synthetic source changed'
        output=root/'plain.txt';materialize_session(store,output)
        text=output.read_text();assert 'synthetic-login' in text and 'synthetic-unrelated-secret' not in text
        assert b'synthetic-login' not in store.read_bytes()
    print('Frozen Opera import, encryption and domain filtering OK (synthetic profile)')


if __name__=='__main__':verify(Path(sys.argv[1]).resolve())
