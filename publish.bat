@echo off

git add --all

set "MSG=%~1"
if "%MSG%"=="" set "MSG=First commit (its literally like 2x times better than uh legacy ASM so yeah yaaayy)"

git status

git commit -m "%MSG%"

git push origin main

pause