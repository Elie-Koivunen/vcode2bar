; vcode2bar - Windows installer (Inno Setup 6.1 or newer). Built by packaging/build.py, which passes:
;   /DAppVersion=1.5.0 /DSourceDir=<PyInstaller output folder> /DOutputDir=<folder> /DRepoDir=<repository>
;   /DAppName /DAppPublisher /DAppURL /DAppWebURL /DAppContact   (read from project.ini - not written here)
;
; Silent installs:  setup.exe /VERYSILENT /CURRENTUSER [/DIR=...] [/TASKS="desktopicon,addtopath"]
;                   Everything the program needs is included: no runtimes or other prerequisites.

#ifndef AppVersion
  #error AppVersion must be defined (run packaging/build.py)
#endif

[Setup]
AppId={{6F1C8A52-3D7E-4B0A-9C21-5E4B7A2D9F13}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppContact}
AppUpdatesURL={#AppURL}/releases
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
LicenseFile={#RepoDir}\LICENSE
SetupIconFile={#RepoDir}\packaging\assets\vcode2bar.ico
UninstallDisplayIcon={app}\vcode2bar.exe
UninstallDisplayName={#AppName} {#AppVersion}
OutputDir={#OutputDir}
OutputBaseFilename=vcode2bar-{#AppVersion}-windows-x64-setup
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ChangesEnvironment=yes
VersionInfoVersion={#AppVersion}
VersionInfoProductName={#AppName}
VersionInfoProductVersion={#AppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "finnish"; MessagesFile: "compiler:Languages\Finnish.isl"
Name: "norwegian"; MessagesFile: "compiler:Languages\Norwegian.isl"
#if FileExists(AddBackslash(CompilerPath) + "Languages\Swedish.isl")
Name: "swedish"; MessagesFile: "compiler:Languages\Swedish.isl"
#endif

[CustomMessages]
english.DesktopIcon=Create a desktop shortcut
english.AddToPath=Add the command-line tool (vcode2bar-cli) to PATH
english.WebVersion=vcode2bar web version
english.Notices=Third-party licences
finnish.DesktopIcon=Luo pikakuvake työpöydälle
finnish.AddToPath=Lisää komentorivityökalu (vcode2bar-cli) PATH-polkuun
finnish.WebVersion=vcode2bar selainversio
finnish.Notices=Kolmansien osapuolten lisenssit
norwegian.DesktopIcon=Lag snarvei på skrivebordet
norwegian.AddToPath=Legg kommandolinjeverktøyet (vcode2bar-cli) til i PATH
norwegian.WebVersion=vcode2bar nettversjon
norwegian.Notices=Tredjepartslisenser
#if FileExists(AddBackslash(CompilerPath) + "Languages\Swedish.isl")
swedish.DesktopIcon=Skapa genväg på skrivbordet
swedish.AddToPath=Lägg till kommandoradsverktyget (vcode2bar-cli) i PATH
swedish.WebVersion=vcode2bar webbversion
swedish.Notices=Tredjepartslicenser
#endif

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; Flags: unchecked
Name: "addtopath"; Description: "{cm:AddToPath}"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\vcode2bar.exe"; WorkingDir: "{userdocs}"
Name: "{group}\{cm:Notices}"; Filename: "{app}\THIRD-PARTY-NOTICES.txt"
Name: "{group}\{cm:WebVersion}"; Filename: "{#AppWebURL}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\vcode2bar.exe"; WorkingDir: "{userdocs}"; Tasks: desktopicon

[Run]
Filename: "{app}\vcode2bar.exe"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
// ---- PATH (only when the "addtopath" task is chosen; removed again on uninstall)
const
  EnvKey = 'Environment';

procedure AddToUserPath(Dir: String);
var
  Paths: String;
begin
  if not RegQueryStringValue(HKCU, EnvKey, 'Path', Paths) then Paths := '';
  if Pos(';' + Uppercase(Dir) + ';', ';' + Uppercase(Paths) + ';') > 0 then exit;
  if (Paths <> '') and (Copy(Paths, Length(Paths), 1) <> ';') then Paths := Paths + ';';
  RegWriteExpandStringValue(HKCU, EnvKey, 'Path', Paths + Dir);
end;

procedure RemoveFromUserPath(Dir: String);
var
  Paths: String;
  P: Integer;
begin
  if not RegQueryStringValue(HKCU, EnvKey, 'Path', Paths) then exit;
  Paths := ';' + Paths + ';';
  P := Pos(';' + Uppercase(Dir) + ';', Uppercase(Paths));
  if P = 0 then exit;
  Delete(Paths, P, Length(Dir) + 1);
  Paths := Copy(Paths, 2, Length(Paths) - 2);
  RegWriteExpandStringValue(HKCU, EnvKey, 'Path', Paths);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then begin
    if WizardIsTaskSelected('addtopath') then AddToUserPath(ExpandConstant('{app}'));
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then RemoveFromUserPath(ExpandConstant('{app}'));
end;
