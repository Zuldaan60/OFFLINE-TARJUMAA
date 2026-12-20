[Setup]
AppId={{A6D0C2A1-81B7-4D43-93F0-0FF1A2400024}
AppName=Tarjumaa Mujahid
AppVersion=0.2.0
AppPublisher=Tarjumaa Mujahid
DefaultDirName={autopf}\Tarjumaa Mujahid
DefaultGroupName=Tarjumaa Mujahid
OutputDir=Output
OutputBaseFilename=Tarjumaa-Mujahid-Setup
SetupIconFile=assets\offline_tarjumaa.ico
UninstallDisplayIcon={app}\TARJUMAA_MUJAHID.exe
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
PrivilegesRequired=admin
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "dist\TARJUMAA_MUJAHID\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Tarjumaa Mujahid"; Filename: "{app}\TARJUMAA_MUJAHID.exe"
Name: "{autodesktop}\Tarjumaa Mujahid"; Filename: "{app}\TARJUMAA_MUJAHID.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Samee calaamad desktop-ka ah"; GroupDescription: "Ikhtiyaarro dheeraad ah:"; Flags: unchecked

[Run]
Filename: "{app}\TARJUMAA_MUJAHID.exe"; Description: "Fur Tarjumaa Mujahid"; Flags: postinstall nowait skipifsilent
