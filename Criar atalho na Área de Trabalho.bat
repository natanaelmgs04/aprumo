@echo off
chcp 65001 >nul
pushd "%~dp0"
rem Cria o atalho "Aprumo" na Área de Trabalho, apontando para "Iniciar Aprumo.bat".
powershell -NoProfile -Command ^
  "$d=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'Aprumo.lnk'));" ^
  "$s.TargetPath=(Join-Path (Get-Location) 'Iniciar Aprumo.bat'); $s.WorkingDirectory=(Get-Location).Path;" ^
  "$s.WindowStyle=7; $s.Description='Abrir o closet no Aprumo'; $s.IconLocation=(Join-Path (Get-Location) 'public\etiqueta.ico');" ^
  "$s.Save(); Write-Host ' Pronto! O atalho Aprumo está na Área de Trabalho.'"
pause
