; Inno Setup script for DiskReport-Setup-<version>.exe. Run build.py: it builds dist\Disk Report first, then this.
; Installs for the current account only (no administrator rights needed), in %LOCALAPPDATA%\Programs\Disk Report.

#ifndef AppVersion
  #define AppVersion "2.1.0"
#endif
#define AppName "Disk Report"
#define AppExe "Disk Report.exe"

[Setup]
AppId={{8F3D2A61-6C3B-4E2A-9B7E-2D7C9E5A1B44}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
; the installer's own file version, in Properties > Details (numbers only, like 2.0.1)
VersionInfoVersion={#AppVersion}
AppPublisher=disk-report
AppPublisherURL=https://github.com/znissou/disk-report
AppSupportURL=https://github.com/znissou/disk-report/issues
DefaultDirName={localappdata}\Programs\{#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputBaseFilename=DiskReport-Setup-{#AppVersion}
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
; app.py holds this mutex while it runs: Setup and the uninstaller ask to close the app first, so they never
; replace or remove its files while it's open
AppMutex=DiskReportApp

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\Disk Report\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; what only the app's window needs. The scans, the settings and the log are asked about below
Type: filesandordirs; Name: "{localappdata}\{#AppName}\webview"
Type: filesandordirs; Name: "{localappdata}\{#AppName}\temp"
Type: dirifempty; Name: "{localappdata}\{#AppName}"

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Data: String;
begin
  if CurUninstallStep <> usPostUninstall then
    exit;
  Data := ExpandConstant('{localappdata}\{#AppName}');
  { a silent uninstall (winget, a script) can't ask, so it keeps them }
  if DirExists(Data) and not UninstallSilent then
    if MsgBox('Also delete your scans, your settings and the log of what you deleted?' + #13#10#13#10 +
              'Choose No if you plan to install Disk Report again: it will open on your latest scan. They are in ' +
              Data, mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      DelTree(Data, True, True, True);
end;
