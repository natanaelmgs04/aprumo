@echo off
chcp 65001 >nul
title Aprumo
pushd "%~dp0"

rem Abre o Aprumo: liga o programa (se ainda não estiver ligado) e abre o closet no navegador.
set "PORT=4322"

where node >nul 2>nul
if errorlevel 1 (
  echo.
  echo  O Aprumo precisa do Node.js 24 ou mais novo para funcionar.
  echo  Vou abrir a página de download. Instale e clique de novo neste arquivo.
  echo.
  start "" https://nodejs.org/pt
  pause
  exit /b 1
)

if not exist node_modules (
  echo  Preparando o Aprumo pela primeira vez. Isso leva um minutinho...
  call npm install --omit=dev
  if errorlevel 1 (
    echo  Não consegui instalar. Verifique a internet e tente de novo.
    pause
    exit /b 1
  )
)

curl -sf -o nul http://localhost:%PORT%/api/looks && goto abrir

start "Aprumo - deixe esta janela aberta" /min cmd /c "npm start"

set /a tentativas=0
:esperar
ping -n 2 127.0.0.1 >nul
curl -sf -o nul http://localhost:%PORT%/api/looks && goto abrir
set /a tentativas+=1
if %tentativas% lss 40 goto esperar
echo  O Aprumo demorou para ligar. Feche esta janela e tente de novo.
pause
exit /b 1

:abrir
start "" http://localhost:%PORT%/
exit /b 0
