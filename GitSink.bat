@echo off
setlocal EnableExtensions DisableDelayedExpansion
REM GitSink 2.0 - manual or Runner mode. Stages ALL changes in this repository.
REM Runner protocol: GITSINK_RUNNER=1 and GITSINK_COMMIT_MESSAGE in environment.
set "GS_MANUAL=1"
if "%GITSINK_RUNNER%"=="1" set "GS_MANUAL=0"
set "GS_RESULT=0"
set "GS_PUSHED="
if "%GS_MANUAL%"=="0" goto message_ready
set "GITSINK_COMMIT_MESSAGE="
echo.
echo GitSink - lancement manuel
set /p "GITSINK_COMMIT_MESSAGE=Message de commit [.] : "
:message_ready
if not defined GITSINK_COMMIT_MESSAGE set "GITSINK_COMMIT_MESSAGE=."
pushd "%~dp0" >nul 2>&1
if errorlevel 1 (
    >&2 echo ERROR [GitSink]: dossier inaccessible.
    set "GS_RESULT=10"
    goto finish
)
set "GS_PUSHED=1"
if not exist ".git" (
    >&2 echo ERROR [GitSink]: marqueur .git absent.
    set "GS_RESULT=11"
    goto finish
)
where git >nul 2>&1
if errorlevel 1 (
    >&2 echo ERROR [GitSink]: git.exe introuvable.
    set "GS_RESULT=12"
    goto finish
)
where powershell.exe >nul 2>&1
if errorlevel 1 (
    >&2 echo ERROR [GitSink]: Windows PowerShell introuvable.
    set "GS_RESULT=13"
    goto finish
)
echo [GitSink] git add --all
git -c core.longpaths=true add --all
if errorlevel 1 (
    >&2 echo ERROR [GitSink]: git add a echoue.
    set "GS_RESULT=20"
    goto finish
)
git diff --cached --quiet
if errorlevel 2 (
    >&2 echo ERROR [GitSink]: inspection de l'index impossible.
    set "GS_RESULT=21"
    goto finish
)
if not errorlevel 1 goto push_changes
echo [GitSink] git commit
REM Le message n'est jamais interpole dans une commande CMD ou PowerShell.
REM Un fichier UTF-8 temporaire preserve les accents, guillemets et metacaracteres.
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $f=[IO.Path]::GetTempFileName(); try { [IO.File]::WriteAllText($f,$env:GITSINK_COMMIT_MESSAGE,[System.Text.UTF8Encoding]::new($false)); & git commit -F $f; $rc=$LASTEXITCODE } catch { [Console]::Error.WriteLine($_.Exception.Message); $rc=1 } finally { Remove-Item -LiteralPath $f -Force -ErrorAction SilentlyContinue }; exit $rc"
if errorlevel 1 (
    >&2 echo ERROR [GitSink]: git commit a echoue. Aucun push.
    set "GS_RESULT=22"
    goto finish
)
goto do_push
:push_changes
echo [GitSink] Aucun changement a committer.
:do_push
echo [GitSink] git push
git -c push.default=simple -c push.followTags=false push
if errorlevel 1 (
    >&2 echo ERROR [GitSink]: git push a echoue.
    set "GS_RESULT=23"
    goto finish
)
echo [GitSink] SUCCESS: push termine.
:finish
if defined GS_PUSHED popd
if "%GS_MANUAL%"=="0" goto return_code
echo.
echo [GitSink] Code de retour : %GS_RESULT%
echo Appuyez sur une touche pour fermer cette fenetre.
pause >nul
:return_code
endlocal & exit /b %GS_RESULT%
