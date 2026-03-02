@echo off
echo Removing .env file from git tracking...

git rm --cached .env
git rm --cached .env.example

echo Done! The .env files are now ignored.
echo.
echo Next steps:
echo 1. git add .gitignore
echo 2. git commit -m "Add .gitignore and remove env files"
echo 3. git push

pause
