; Inno Setup script for ControlLicencias
#define MyAppName "ControlLicencias"
#define MyAppVersion "1.0.0"
#define MyAppPublisher ""
#define MyAppExeName "ControlLicencias.exe"
#define MyDistDir "dist\\ControlLicencias"

[Setup]
AppId={{C6FE0B9B-9D8F-4E9E-9B4C-1B8A2DBD5F10}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={pf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableDirPage=no
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=ControlLicencias-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear un icono en el Escritorio"; GroupDescription: "Tareas adicionales:"; Flags: unchecked

[Files]
Source: "{#MyDistDir}\\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\\{#MyAppExeName}"
Name: "{userdesktop}\{#MyAppName}"; Filename: "{app}\\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\\{#MyAppExeName}"; Description: "Ejecutar {#MyAppName}"; Flags: nowait postinstall skipifsilent
