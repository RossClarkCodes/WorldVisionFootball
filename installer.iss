[Setup]
AppName=World Vision Toss Tracker
AppVersion=1.0.0
AppPublisher=World Vision
DefaultDirName={localappdata}\WorldVisionTossTracker
DefaultGroupName=World Vision Toss Tracker
OutputDir=.
OutputBaseFilename=WorldVisionTossTracker_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\WorldVisionTossTracker.exe
; Optional: provide an .ico if you have one
; SetupIconFile=assets\logo.ico

[Files]
; Copy entire built app folder from PyInstaller one-folder build
Source: "dist\WorldVisionTossTracker\*"; DestDir: "{app}"; Flags: recursesubdirs
; Optional: bundle VC++ Redistributable installer (place file in prereqs\ first)
Source: "prereqs\vcredist_x64.exe"; DestDir: "{tmp}"; Flags: ignoreversion skipifsourcedoesntexist

[Icons]
; Start Menu shortcut
Name: "{group}\World Vision Toss Tracker"; Filename: "{app}\WorldVisionTossTracker.exe"; WorkingDir: "{app}"
; Desktop shortcut (task-controlled)
Name: "{commondesktop}\World Vision Toss Tracker"; Filename: "{app}\WorldVisionTossTracker.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop icon"; GroupDescription: "Additional icons:"; Flags: unchecked

[Run]
; Offer to launch the app after install
Filename: "{app}\WorldVisionTossTracker.exe"; Description: "Launch World Vision Toss Tracker"; Flags: nowait postinstall skipifsilent
; Optional: install VC++ redist silently if not present
Filename: "{tmp}\\vcredist_x64.exe"; Parameters: "/quiet /norestart"; StatusMsg: "Installing Microsoft Visual C++ Redistributable..."; Flags: skipifsilent; Check: (not IsVCppRedistInstalled) and FileExists(ExpandConstant('{tmp}\\vcredist_x64.exe'))

[Code]
// Basic check for VC++ 2015-2022 x64 redist (Installed=1 under VC\Runtimes\x64)
function IsVCppRedistInstalled: Boolean;
var
  Installed: Cardinal;
begin
  Result := False;
  if RegQueryDWordValue(HKLM, 'SOFTWARE\\Microsoft\\VisualStudio\\14.0\\VC\\Runtimes\\x64', 'Installed', Installed) then
  begin
    Result := (Installed = 1);
  end
  else if RegQueryDWordValue(HKLM64, 'SOFTWARE\\Microsoft\\VisualStudio\\14.0\\VC\\Runtimes\\x64', 'Installed', Installed) then
  begin
    Result := (Installed = 1);
  end;
end;


