; Script Inno Setup pour EFinance v2.5.0
; Système de Gestion Financière pour Églises
; Copyright © 2025 AKm

[Setup]
; Informations de l'application
AppName=EFinance
AppVersion=2.5.7
AppPublisher=AKm.AESC
AppPublisherURL=https://github.com/12AKm/efinance
AppSupportURL=https://github.com/12AKm/efinance/issues
AppUpdatesURL=https://github.com/12AKm/efinance/releases
AppCopyright=Copyright © 2025 AKm.AESC. Tous droits réservés.
VersionInfoVersion=2.5.0.0
VersionInfoDescription=EFinance - Application de Gestion Financière pour Eglise

; Dossiers d'installation
DefaultDirName={autopf}\EFinance
DefaultGroupName=EFinance
DisableProgramGroupPage=yes

; Fichiers de sortie
OutputDir=Output
OutputBaseFilename=EFinance_v2.5.0_Setup
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\icon.ico

; Compression
Compression=lzma2/max
SolidCompression=yes

; Style
WizardStyle=modern
DisableWelcomePage=no

; Privilèges - Requis pour installation 'All Users' (Program Files)
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=commandline

; Architecture
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"; GroupDescription: "Raccourcis additionnels:"
Name: "quicklaunchicon"; Description: "Créer un raccourci dans la barre de lancement rapide"; GroupDescription: "Raccourcis additionnels:"; Flags: unchecked

[Files]
; Exécutable principal et tous les fichiers nécessaires
Source: "dist\EFinance\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; Fichier icône
Source: "icon.ico"; DestDir: "{app}"; Flags: ignoreversion

; Documentation (optionnelle)
Source: "README.md"; DestDir: "{app}\Documentation"; Flags: ignoreversion skipifsourcedoesntexist

[Icons]
; Menu Démarrer
Name: "{group}\EFinance"; Filename: "{app}\EFinance.exe"; IconFilename: "{app}\icon.ico"
Name: "{group}\Documentation"; Filename: "{app}\Documentation"; Check: DirExists(ExpandConstant('{app}\Documentation'))
Name: "{group}\{cm:UninstallProgram,EFinance}"; Filename: "{uninstallexe}"

; Bureau
Name: "{autodesktop}\EFinance"; Filename: "{app}\EFinance.exe"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon

; Barre de lancement rapide
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\EFinance"; Filename: "{app}\EFinance.exe"; Tasks: quicklaunchicon

[Registry]
; Association de fichier (optionnel - pour futurs exports)
Root: HKCR; Subkey: ".efinance"; ValueType: string; ValueName: ""; ValueData: "EFinanceDocument"; Flags: uninsdeletevalue
Root: HKCR; Subkey: "EFinanceDocument"; ValueType: string; ValueName: ""; ValueData: "EFinance Document"; Flags: uninsdeletekey
Root: HKCR; Subkey: "EFinanceDocument\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\icon.ico,0"
Root: HKCR; Subkey: "EFinanceDocument\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\EFinance.exe"" ""%1"""

[Run]
Filename: "{app}\EFinance.exe"; Description: "Lancer EFinance maintenant"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Supprimer les fichiers de log lors de la désinstallation
Type: files; Name: "{app}\efinance.log"

[Code]
// Message personnalisé de bienvenue
function InitializeSetup(): Boolean;
begin
  Result := True;
  MsgBox('Bienvenue dans l''installation d''EFinance v2.5.0' + #13#10#13#10 + 
         'Application de Gestion Financière pour Eglise' + #13#10#13#10 +
         'Fonctionnalités:' + #13#10 +
         '• Gestion des Revenus et Dépenses' + #13#10 +
         '• Suivi des Dîmes et Offrandes' + #13#10 +
         '• Gestion des Employés et Salaires' + #13#10 +
         '• Budget Annuel et Rapports' + #13#10 +
         '• Export PDF des rapports' + #13#10#13#10 +
         'Nouveautés v2.5.0:' + #13#10 +
         '✅ Sécurité renforcée (chiffrement automatique)' + #13#10 +
         '✅ Performance optimisée (démarrage 70% plus rapide)' + #13#10 +
         '✅ Navigation instantanée entre sections' + #13#10 +
         '✅ Interface modernisée', 
         mbInformation, MB_OK);
end;

// Message après installation
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    MsgBox('Installation terminée avec succès!' + #13#10#13#10 +
           '⚠️ IMPORTANT - Sécurité:' + #13#10 +
           '1. Vos données sont chiffrées automatiquement' + #13#10 +
           '2. Une clé de chiffrement unique a été générée' + #13#10 +
           '3. Sauvegardez cette clé (Menu Fichier > Sauvegarder la clé)' + #13#10 +
           '4. CONSERVEZ cette sauvegarde en lieu sûr' + #13#10 +
           '5. Sans la clé, vos données sont irrécupérables' + #13#10#13#10 +
           'Emplacement des données:' + #13#10 +
           '%LOCALAPPDATA%\EFinance' + #13#10#13#10 +
           'Pour toute question, consultez la documentation.', 
           mbInformation, MB_OK);
  end;
end;

// Vérifier si l'application est en cours d'exécution
function InitializeUninstall(): Boolean;
var
  ResultCode: Integer;
begin
  Result := True;
  if CheckForMutexes('EFinanceAppMutex') then
  begin
    if MsgBox('EFinance est actuellement en cours d''exécution.' + #13#10 +
              'Voulez-vous le fermer et continuer la désinstallation?',
              mbConfirmation, MB_YESNO) = IDYES then
    begin
      // Tenter de fermer l'application
      Exec('taskkill.exe', '/F /IM EFinance.exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
      Result := True;
    end
    else
      Result := False;
  end;
end;