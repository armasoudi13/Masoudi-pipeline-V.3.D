$ErrorActionPreference = 'Stop'
$env:PATH = (Resolve-Path '.tools/wix').Path + ';' + $env:PATH
& .tools/jdk21.0.13_1/bin/jpackage.exe --type msi --name Masoudi-Pipeline --app-version 3.0.4 --input target/app --main-jar pipeline-3.D.jar --main-class org.masoudi.Launcher --icon scripts/icon.ico --dest installer --win-shortcut --win-menu --win-per-user-install --add-modules java.se,jdk.unsupported,jdk.unsupported.desktop,jdk.crypto.ec
exit $LASTEXITCODE
