# Third-party software

Albumilataaja's own code is MIT licensed. The executable invokes separate command-line engines in hidden child processes. They are included for end users; no console commands are required.

- yt-dlp 2026.11.23: https://github.com/yt-dlp/yt-dlp/tree/2026.11.23 . The upstream Windows executable incorporates third-party components; see https://github.com/yt-dlp/yt-dlp#license . Source: https://github.com/yt-dlp/yt-dlp/archive/refs/tags/2026.11.23.zip .
- spotDL 4.6.0 (MIT), packaged from PyPI with the MIT-licensed `lahdekoodi/spotify_worker.py` audio bridge: https://github.com/spotDL/spotify-downloader/tree/v4.6.0 . Source: https://github.com/spotDL/spotify-downloader/archive/refs/tags/v4.6.0.zip .
- FFmpeg N-129351-gcf5dd2e0b9 (GPLv3 build): https://github.com/yt-dlp/FFmpeg-Builds/releases/tag/autobuild-2026-11-28-21-46 . FFmpeg source: https://github.com/FFmpeg/FFmpeg/tree/cf5dd2e0b9 . Build scripts and dependency recipes: https://github.com/yt-dlp/FFmpeg-Builds . A copy of FFmpeg's license accompanies the binaries in licenses/FFmpeg.txt. FFmpeg is an independent program, not linked into Albumilataaja.
- Deno: https://github.com/denoland/deno (MIT). Pinned release and binary checksum are recorded in lahdekoodi/tools-lock.json. Upstream dependency sources and notices are available in the matching Deno source tree.
- ytmusicapi 1.12.4 (MIT): https://github.com/sigma67/ytmusicapi . Unofficial read-only YouTube Music client.
- Python 3.14 (PSF): https://www.python.org/ . Requests (Apache-2.0), urllib3 (MIT), certifi (MPL-2.0), charset-normalizer (MIT), idna (BSD-3-Clause), Tcl/Tk (Tcl/Tk license).
- PyInstaller 6.22.3: GPLv2 with a bootloader exception permitting distribution of bundled applications. https://pyinstaller.org/en/stable/license.html
- Inno Setup: https://jrsoftware.org/ . Installer compiler, not installed by the resulting end-user package.

License texts are in licenses/. For corresponding third-party sources, exact versions, original upstream repositories and build recipes are linked above and in tools-lock.json. These components retain their original licenses.

## Separate Spotify catalog worker

`tools/catalog.exe` runs as an independent GPL-3.0-or-later process. Its source is `lahdekoodi/spotify_catalog.py`, also included as `licenses/catalog-source.py`. It uses SpotAPI 1.2.8 (GPLv3) for public metadata: https://pypi.org/project/spotapi/1.2.8/ (source distribution available under Download files). The MIT-licensed UI exchanges JSON files with this worker and does not import it. No Spotify account credentials are used.

Worker dependencies include curl_cffi (MIT), cffi (MIT), Pillow (HPND), pycparser (BSD), readerwriterlock (MIT), typing_extensions (PSF), validators (MIT), pyotp (MIT), beautifulsoup4 (MIT), soupsieve (MIT), websockets (BSD), and colorama (BSD). Their license notices are included in licenses/.

The desktop interface uses CustomTkinter 6.0.0 (MIT) and darkdetect 0.8.0 (BSD-3-Clause). License texts are included in licenses/.

The Spotify worker delegates YouTube audio extraction to the separate pinned yt-dlp executable. Its build-time Python dependency versions and available license texts are included in `licenses/python-dependencies.txt` in release packages.

The explicit browser-session import runs locally in the Spotify worker using the Python yt-dlp 2026.11.23 cookie reader and pycryptodomex 3.23.0 (BSD/public-domain components). Their supplied notices are included in `licenses/python-dependencies.txt`. Windows DPAPI protects imported sessions for the current Windows user. Browser databases are not modified; only YouTube cookies are retained in the imported session.
