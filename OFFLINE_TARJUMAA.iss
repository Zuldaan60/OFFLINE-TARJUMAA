[Setup]
AppId={{A6D0C2A1-81B7-4D43-93F0-0FF1A2400024}
AppName=OFFLINE TARJUMAA
AppVersion=0.2.0
AppPublisher=OFFLINE TARJUMAA
DefaultDirName={autopf}\\OFFLINE TARJUMAA
DefaultGroupName=OFFLINE TARJUMAA
OutputDir=Output
OutputBaseFilename=OFFLINE-TARJUMAA-Setup
SetupIconFile=assets\\offline_tarjumaa.ico
UninstallDisplayIcon={app}\\OFFLINE_TARJUMAA.exe
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
PrivilegesRequired=admin
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "dist\\OFFLINE_TARJUMAA\\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\\OFFLINE TARJUMAA"; Filename: "{app}\\OFFLINE_TARJUMAA.exe"
Name: "{autodesktop}\\OFFLINE TARJUMAA"; Filename: "{app}\\OFFLINE_TARJUMAA.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Samee calaamad desktop-ka ah"; GroupDescription: "Ikhtiyaarro dheeraad ah:"; Flags: unchecked

[Run]
Filename: "{app}\\OFFLINE_TARJUMAA.exe"; Description: "Fur OFFLINE TARJUMAA"; Flags: postinstall nowait skipifsilent
