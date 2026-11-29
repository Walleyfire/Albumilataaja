#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#ifndef PackageDir
  #define PackageDir ".."
#endif
#ifndef OutputDirPath
  #define OutputDirPath "..\.."
#endif
[Setup]
AppId={{D2414ED4-C8AA-4D8B-9F85-B8074C7894DE}
AppName=Albumilataaja
AppVersion={#AppVersion}
AppPublisher=Walleyfire
AppPublisherURL=https://github.com/Walleyfire/Albumilataaja
AppSupportURL=https://github.com/Walleyfire/Albumilataaja/issues
AppUpdatesURL=https://github.com/Walleyfire/Albumilataaja/releases
DefaultDirName={localappdata}\Programs\Albumilataaja
DefaultGroupName=Albumilataaja
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir={#OutputDirPath}
OutputBaseFilename=Albumilataaja-Setup
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
CloseApplicationsFilter=Albumilataaja.exe
RestartApplications=no
UninstallDisplayIcon={app}\Albumilataaja.exe
SetupIconFile=app.ico
SetupLogging=yes
[Languages]
Name: "finnish"; MessagesFile: "compiler:Languages\Finnish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"
[Tasks]
Name: "desktopicon"; Description: "Luo pikakuvake työpöydälle"; GroupDescription: "Pikakuvakkeet:"
[Files]
Source: "{#PackageDir}\tools\tools-versions.json"; Flags: dontcopy
Source: "{#PackageDir}\Albumilataaja.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PackageDir}\tools\*"; DestDir: "{app}\tools"; Excludes: "yt-dlp.exe,deno.exe,ffmpeg.exe,ffprobe.exe,tools-versions.json"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#PackageDir}\tools\yt-dlp.exe"; DestDir: "{app}\tools"; Flags: ignoreversion; Check: InstallTool('yt-dlp')
Source: "{#PackageDir}\tools\deno.exe"; DestDir: "{app}\tools"; Flags: ignoreversion; Check: InstallTool('deno')
Source: "{#PackageDir}\tools\ffmpeg.exe"; DestDir: "{app}\tools"; Flags: ignoreversion; Check: InstallTool('ffmpeg')
Source: "{#PackageDir}\tools\ffprobe.exe"; DestDir: "{app}\tools"; Flags: ignoreversion; Check: InstallTool('ffmpeg')
Source: "{#PackageDir}\licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#PackageDir}\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PackageDir}\THIRD_PARTY.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PackageDir}\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Albumilataaja"; Filename: "{app}\Albumilataaja.exe"
Name: "{autodesktop}\Albumilataaja"; Filename: "{app}\Albumilataaja.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\Albumilataaja.exe"; Description: "Käynnistä Albumilataaja"; Flags: nowait postinstall skipifsilent; Check: not IsUpdateMode
Filename: "{app}\Albumilataaja.exe"; Flags: nowait; Check: IsUpdateMode
[Code]
var
  BundledVersions, InstalledVersions: String;
  KeepYtDlp, KeepDeno, KeepFFmpeg: Boolean;

function ToolVersion(Data, Key: String): String;
var
  P, I: Integer;
begin
  Result := '';
  P := Pos('"' + Key + '"', Data);
  if P = 0 then Exit;
  Delete(Data, 1, P + Length(Key) + 1);
  Data := Trim(Data);
  if (Length(Data) = 0) or (Data[1] <> ':') then Exit;
  Delete(Data, 1, 1);
  Data := Trim(Data);
  if (Length(Data) = 0) or (Data[1] <> '"') then Exit;
  Delete(Data, 1, 1);
  P := Pos('"', Data);
  if P = 0 then Exit;
  Result := Copy(Data, 1, P - 1);
  { Versions written by the app are flat ASCII tags, never JSON escapes. }
  for I := 1 to Length(Result) do
    if Pos(Result[I], 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_') = 0 then
    begin
      Result := '';
      Exit;
    end;
end;

function NextVersionNumber(var Value: String): Integer;
var
  Digits: String;
begin
  Digits := '';
  while Length(Value) > 0 do
  begin
    if Pos(Value[1], '0123456789') > 0 then Break;
    Delete(Value, 1, 1);
  end;
  while Length(Value) > 0 do
  begin
    if Pos(Value[1], '0123456789') = 0 then Break;
    Digits := Digits + Value[1];
    Delete(Value, 1, 1);
  end;
  Result := StrToIntDef(Digits, 0);
end;

function IsNewer(Available, Current: String): Boolean;
var
  A, B: Integer;
begin
  Result := False;
  if (Available = '') or (Current = '') then Exit;
  while (Length(Available) > 0) or (Length(Current) > 0) do
  begin
    A := NextVersionNumber(Available);
    B := NextVersionNumber(Current);
    if A > B then begin Result := True; Exit; end;
    if A < B then Exit;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Data: AnsiString;
begin
  Result := '';
  if not FileExists(ExpandConstant('{tmp}\tools-versions.json')) then
    ExtractTemporaryFile('tools-versions.json');
  if not LoadStringFromFile(ExpandConstant('{tmp}\tools-versions.json'), Data) then
  begin
    Result := 'Bundled tool version metadata is missing.';
    Exit;
  end;
  BundledVersions := String(Data);
  InstalledVersions := '';
  if LoadStringFromFile(ExpandConstant('{app}\tools\tools-versions.json'), Data) then
    InstalledVersions := String(Data);
  KeepYtDlp := FileExists(ExpandConstant('{app}\tools\yt-dlp.exe')) and
    IsNewer(ToolVersion(InstalledVersions, 'yt-dlp'), ToolVersion(BundledVersions, 'yt-dlp'));
  KeepDeno := FileExists(ExpandConstant('{app}\tools\deno.exe')) and
    IsNewer(ToolVersion(InstalledVersions, 'deno'), ToolVersion(BundledVersions, 'deno'));
  { FFmpeg and ffprobe must always remain a matching pair. }
  KeepFFmpeg := FileExists(ExpandConstant('{app}\tools\ffmpeg.exe')) and
    FileExists(ExpandConstant('{app}\tools\ffprobe.exe')) and
    IsNewer(ToolVersion(InstalledVersions, 'ffmpeg'), ToolVersion(BundledVersions, 'ffmpeg'));
end;

function InstallTool(Key: String): Boolean;
begin
  Result := True;
  if Key = 'yt-dlp' then Result := not KeepYtDlp;
  if Key = 'deno' then Result := not KeepDeno;
  if Key = 'ffmpeg' then Result := not KeepFFmpeg;
end;

function EffectiveVersion(Key: String): String;
begin
  if InstallTool(Key) then Result := ToolVersion(BundledVersions, Key)
  else Result := ToolVersion(InstalledVersions, Key);
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Data: String;
begin
  if CurStep = ssPostInstall then
  begin
    ForceDirectories(ExpandConstant('{app}\tools'));
    Data := '{"yt-dlp":"' + EffectiveVersion('yt-dlp') + '","deno":"' + EffectiveVersion('deno') +
      '","ffmpeg":"' + EffectiveVersion('ffmpeg') + '","spotdl":"' + ToolVersion(BundledVersions, 'spotdl') + '"}';
    if not SaveStringToFile(ExpandConstant('{app}\tools\tools-versions.json'), AnsiString(Data), False) then
      RaiseException('Unable to save installed tool versions.');
  end;
end;

function SetEnvironmentVariableW(Name, Value: String): Integer;
  external 'SetEnvironmentVariableW@kernel32.dll stdcall';

function InitializeSetup: Boolean;
begin
  { Older app versions pass their onefile runtime environment to Setup.
    Reset it in Setup as well, so upgrading from those versions is safe. }
  Result := SetEnvironmentVariableW('PYINSTALLER_RESET_ENVIRONMENT', '1') <> 0;
end;

function IsUpdateMode: Boolean;
begin
  Result := ExpandConstant('{param:UPDATEAPP|0}') = '1';
end;
