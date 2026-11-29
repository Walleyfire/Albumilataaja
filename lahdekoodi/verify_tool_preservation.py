"""Run an isolated Setup probe against newer/older/missing tool fixtures."""
import argparse,json,re,subprocess,tempfile
from pathlib import Path


def verify(iscc,work):
    source=Path(__file__).with_name('installer.iss').read_text(encoding='utf-8')
    work=Path(work).resolve();work.mkdir(parents=True,exist_ok=True)
    package=work/'package';tools=package/'tools';tools.mkdir(parents=True,exist_ok=True)
    bundled={'yt-dlp':'2026.11.23','deno':'v2.9.8','ffmpeg':'autobuild-2026-11-24-02-40','spotdl':'v4.6.0'}
    external={'yt-dlp':['yt-dlp.exe'],'deno':['deno.exe'],'ffmpeg':['ffmpeg.exe','ffprobe.exe']}
    for filename in ['Albumilataaja.exe','README.md','THIRD_PARTY.md','LICENSE']:(package/filename).write_bytes(b'bundled-app')
    (package/'licenses').mkdir(exist_ok=True);(package/'licenses'/'test.txt').write_bytes(b'bundled-license')
    for filename in [*sum(external.values(),[]),'spotdl.exe','youtube-parallel.exe','catalog.exe']:(tools/filename).write_bytes(b'MZbundled-'+filename.encode())
    (tools/'tools-versions.json').write_text(json.dumps(bundled))
    source=re.sub(r'^AppId=.*$','AppId=Albumilataaja.ToolPreservationProbe',source,flags=re.M)
    source=source.replace('OutputBaseFilename=Albumilataaja-Setup','OutputBaseFilename=ToolPreservation-Probe')
    source=source.replace('SetupIconFile=app.ico','SetupIconFile='+str(Path(__file__).with_name('app.ico').resolve()))
    source=re.sub(r'\[Icons\].*?(?=\[Code\])','',source,flags=re.S)
    script=work/'probe.iss';script.write_text(source,encoding='utf-8')
    subprocess.run([str(iscc),'/DPackageDir='+str(package),'/DOutputDirPath='+str(work),str(script)],check=True,stdout=subprocess.DEVNULL)
    newer={'yt-dlp':'2026.11.30','deno':'v2.10.1','ffmpeg':'autobuild-2026-11-28-21-46','spotdl':'v4.5.0'}
    older={'yt-dlp':'2026.10.26','deno':'v2.9.7','ffmpeg':'autobuild-2026-11-09-23-32','spotdl':'v4.5.0'}
    scenarios=[('fresh',None,set(),[]),('newer-and-reinstall',newer,set(external),[]),('older',older,set(),[]),('mixed',dict(newer,deno='v2.9.7'),{'yt-dlp','ffmpeg'},[]),('missing-ffprobe',newer,{'yt-dlp','deno'},['ffprobe.exe']),('missing-metadata',None,set(),[])]
    for name,installed,preserved,missing in scenarios:
        install=work/name;installed_tools=install/'tools';installed_tools.mkdir(parents=True,exist_ok=True)
        if name!='fresh':
            for filename in [*sum(external.values(),[]),'spotdl.exe','youtube-parallel.exe','catalog.exe']:(installed_tools/filename).write_bytes(b'MZinstalled-'+filename.encode())
        if installed:(installed_tools/'tools-versions.json').write_text(json.dumps(installed))
        for filename in missing:(installed_tools/filename).unlink()
        for attempt in range(2 if name=='newer-and-reinstall' else 1):
            subprocess.run([str(work/'ToolPreservation-Probe.exe'),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/NOICONS','/TASKS=','/DIR='+str(install),'/LOG='+str(work/(name+str(attempt)+'.log'))],check=True,timeout=45)
            versions=json.loads((installed_tools/'tools-versions.json').read_text())
            for key,files in external.items():
                assert versions[key]==(installed[key] if key in preserved else bundled[key]),(name,key,versions)
                for filename in files:
                    prefix=b'MZinstalled-' if key in preserved else b'MZbundled-'
                    assert (installed_tools/filename).read_bytes()==prefix+filename.encode(),(name,filename)
            assert versions['spotdl']==bundled['spotdl']
            for filename in ['spotdl.exe','youtube-parallel.exe','catalog.exe']:assert (installed_tools/filename).read_bytes()==b'MZbundled-'+filename.encode()
            assert (install/'Albumilataaja.exe').read_bytes()==b'bundled-app'
        subprocess.run([str(install/'unins000.exe'),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART'],check=True,timeout=30)
        print('PASS: installer tools '+name,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--iscc',required=True);p.add_argument('--work',required=True);args=p.parse_args();verify(args.iscc,args.work)
