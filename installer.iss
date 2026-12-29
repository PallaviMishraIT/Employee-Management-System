#ifndef Version
  #define Version "1.0.0"
#endif
[Setup]
AppName=Employee Management System
AppVersion={#Version}
DefaultDirName={autopf}\EMS
DefaultGroupName=Employee Management System
PrivilegesRequired=lowest
OutputDir=output
OutputBaseFilename=EMS-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\EMS.exe

[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"

[Files]
Source: "dist\EMS\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\Employee Management System"; Filename: "{app}\EMS.exe"
Name: "{autodesktop}\Employee Management System"; Filename: "{app}\EMS.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\EMS.exe"; Description: "Start now"; Flags: nowait postinstall skipifsilent
