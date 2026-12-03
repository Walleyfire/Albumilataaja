param([string]$Iscc = '')
$ErrorActionPreference = 'Stop'
$source = $PSScriptRoot
$repo = Split-Path $source -Parent
$package = Join-Path $repo 'dist\Albumilataaja'
New-Item -ItemType Directory -Force $package | Out-Null
python -m pip install -r (Join-Path $source 'requirements.txt')
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
python -m unittest discover -s $source -v
if ($LASTEXITCODE) { throw 'Tests failed' }
python (Join-Path $source 'fetch_tools.py') (Join-Path $package 'tools')
if ($LASTEXITCODE) { throw 'Tool download failed' }
python -m PyInstaller --noconfirm --clean --console --onefile --name youtube-parallel --distpath (Join-Path $package 'tools') --workpath (Join-Path $repo 'build-youtube') --specpath (Join-Path $repo 'build-youtube') (Join-Path $source 'youtube_parallel.py')
if ($LASTEXITCODE) { throw 'Parallel YouTube worker build failed' }
& (Join-Path $package 'tools\youtube-parallel.exe') --self-test
if ($LASTEXITCODE) { throw 'Parallel YouTube worker dependency check failed' }
python -m PyInstaller --noconfirm --clean --console --onefile --name spotdl --distpath (Join-Path $package 'tools') --workpath (Join-Path $repo 'build-spotify') --specpath (Join-Path $repo 'build-spotify') --collect-all spotdl --collect-all ytmusicapi --collect-all pykakasi --collect-all curl_cffi --collect-all Cryptodome (Join-Path $source 'spotify_worker.py')
if ($LASTEXITCODE) { throw 'Spotify worker build failed' }
& (Join-Path $package 'tools\spotdl.exe') --self-test
if ($LASTEXITCODE) { throw 'Spotify worker dependency check failed' }
python (Join-Path $source 'verify_browser_import.py') (Join-Path $package 'tools\spotdl.exe')
if ($LASTEXITCODE) { throw 'Frozen browser import check failed' }
python -m PyInstaller --noconfirm --clean --console --onefile --name catalog --distpath (Join-Path $package 'tools') --workpath (Join-Path $repo 'build-catalog') --specpath (Join-Path $repo 'build-catalog') --collect-all spotapi --collect-all curl_cffi (Join-Path $source 'spotify_catalog.py')
if ($LASTEXITCODE) { throw 'Catalog worker build failed' }
& (Join-Path $package 'tools\catalog.exe') --self-test
if ($LASTEXITCODE) { throw 'Catalog worker dependency check failed' }
python -m PyInstaller --noconfirm --clean --windowed --onefile --name Albumilataaja --icon (Join-Path $source 'app.ico') --add-data "$(Join-Path $source 'app.ico');." --distpath $package --workpath (Join-Path $repo 'build') --specpath (Join-Path $repo 'build') --collect-all ytmusicapi --collect-all customtkinter (Join-Path $source 'app.py')
if ($LASTEXITCODE) { throw 'Application build failed' }
Copy-Item -LiteralPath (Join-Path $repo 'licenses') -Destination $package -Recurse -Force
python (Join-Path $source 'package_notices.py') (Join-Path $package 'licenses\python-dependencies.txt')
if ($LASTEXITCODE) { throw 'Dependency notices failed' }
Copy-Item -LiteralPath (Join-Path $repo 'README.md'),(Join-Path $repo 'THIRD_PARTY.md'),(Join-Path $repo 'LICENSE') -Destination $package -Force
$versionLine = Select-String -LiteralPath (Join-Path $source 'app.py') -Pattern "^VERSION = '([0-9.]+)'"
$appVersion = $versionLine.Matches[0].Groups[1].Value
if (-not $Iscc) {
  $candidates = @('C:\Program Files (x86)\Inno Setup 6\ISCC.exe','C:\Program Files\Inno Setup 7\ISCC.exe')
  $Iscc = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
}
if (-not $Iscc) { throw 'Install Inno Setup 6/7 or provide -Iscc with the compiler path.' }
python (Join-Path $source 'verify_restart.py') --iscc $Iscc --package $package --work (Join-Path $repo 'build-restart')
if ($LASTEXITCODE) { throw 'Installer restart regression failed' }
python (Join-Path $source 'verify_tool_preservation.py') --iscc $Iscc --work (Join-Path $repo 'build-tool-preservation')
if ($LASTEXITCODE) { throw 'Installer tool preservation regression failed' }
$dist = Join-Path $repo 'dist'
& $Iscc "/DAppVersion=$appVersion" "/DPackageDir=$package" "/DOutputDirPath=$dist" (Join-Path $source 'installer.iss')
if ($LASTEXITCODE) { throw 'Installer build failed' }
$installer=Join-Path $dist 'Albumilataaja-Setup.exe'
$hash=(Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -LiteralPath (Join-Path $dist 'SHA256SUMS.txt') -Value "$hash  Albumilataaja-Setup.exe" -Encoding ascii
$portable=Join-Path $dist 'Albumilataaja-portable.zip'
Compress-Archive -LiteralPath $package -DestinationPath $portable -Force
$portableHash=(Get-FileHash -LiteralPath $portable -Algorithm SHA256).Hash.ToLowerInvariant()
Add-Content -LiteralPath (Join-Path $dist 'SHA256SUMS.txt') -Value "$portableHash  Albumilataaja-portable.zip" -Encoding ascii
Write-Output "Built Albumilataaja $appVersion in $dist"
