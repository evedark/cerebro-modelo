@echo off
rem Atalho do cerebro: carrega o compilador C++ antes de chamar o guide.py do motion guide.
rem O engine\compile.cmd do autor quebra quando o "cl" nao esta no PATH: o caminho
rem "Program Files (x86)" fecha o bloco if do .cmd antes da hora. Aqui o cl ja entra no PATH.
rem Uso: render.cmd starter   |   render.cmd minha-cena --shot 2   |   render.cmd --new minha-cena
setlocal
pushd "%~dp0" || exit /b 1
rem Um PATH com aspa sobrando (ex.: C:\Program Files\dotnet") quebra o vcvars64.bat do Visual Studio.
rem Tirar as aspas aqui evita isso.
set "PATH=%PATH:"=%"
where cl >nul 2>nul
if not errorlevel 1 goto run
rem Roda o vswhere de dentro da pasta dele: assim o caminho com espacos e parenteses nao entra no for.
set "VSDIR="
pushd "%ProgramFiles(x86)%\Microsoft Visual Studio\Installer" 2>nul || goto semvswhere
if not exist vswhere.exe goto semvswhere_pop
.\vswhere.exe -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath > "%TEMP%\motion-guide-vsdir.txt"
popd
set /p VSDIR=<"%TEMP%\motion-guide-vsdir.txt"
if defined VSDIR goto achou
goto semvswhere
:semvswhere_pop
popd
:semvswhere
rem Se o vswhere.exe nao existir (acontece mesmo com o Build Tools instalado),
rem procura o vcvars64.bat nas pastas padrao do VS 2022.
for %%E in (BuildTools Community Professional Enterprise) do if exist "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\%%E\VC\Auxiliary\Build\vcvars64.bat" set "VSDIR=%ProgramFiles(x86)%\Microsoft Visual Studio\2022\%%E"
for %%E in (BuildTools Community Professional Enterprise) do if exist "%ProgramFiles%\Microsoft Visual Studio\2022\%%E\VC\Auxiliary\Build\vcvars64.bat" set "VSDIR=%ProgramFiles%\Microsoft Visual Studio\2022\%%E"
if not defined VSDIR goto novs
:achou
call "%VSDIR%\VC\Auxiliary\Build\vcvars64.bat" >nul
:run
python guide.py %*
set "RC=%errorlevel%"
popd
exit /b %RC%
:novs
echo Visual Studio Build Tools (C++) nao encontrado. Rode a instalacao de novo (skill configurar) ou veja docs\SETUP.md.
popd
exit /b 1
