@echo off
chcp 65001 >nul
cd /d "%~dp0"

rem первый запуск: ставим openpyxl в свою папку .venv, в систему ничего не лезет
if not exist ".venv\Scripts\python.exe" (
    echo First run, installing...
    py -3 -m venv .venv 2>/dev/null || python -m venv .venv
    if not exist ".venv\Scripts\python.exe" (
        echo Python not found. Install it from python.org and check "Add to PATH"
        pause
        exit /b 1
    )
    ".venv\Scripts\python.exe" -m pip install -q -r requirements.txt
)

rem два файла перетащили на кнопку - сравниваем их, иначе берём папку "прайсы"
if "%~2"=="" (
    ".venv\Scripts\python.exe" compare.py --folder
) else (
    ".venv\Scripts\python.exe" compare.py --by-date "%~1" "%~2"
)
echo.
pause
