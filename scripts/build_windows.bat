@echo off
setlocal

py -m pip install --upgrade pip
py -m pip install pyinstaller
py -m PyInstaller --noconfirm BudgetMaison.spec

echo.
echo Build termine. Executable disponible dans dist\BudgetMaison\BudgetMaison.exe
