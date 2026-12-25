@echo off
chcp 65001 >nul

rem файлы, перетащенные на кнопку, запоминаем до смены папки, тогда и относительные пути из консоли не ломаются
set "OLD=%~f1"
set "NEW=%~f2"

rem pushd, а не cd /d: так кнопка работает и из сетевой папки
pushd "%~dp0"

rem первый запуск: ставим openpyxl в свою папку .venv, в системный питон не лезем
if not exist ".venv\Scripts\python.exe" (
    echo First run, setting up...
    py -3 -m venv .venv 2>nul || python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
    echo Python not found. Install it from python.org and check "Add to PATH"
    goto fail
)

rem openpyxl проверяем отдельно: если прошлая установка оборвалась, .venv уже есть, а модуля нет
".venv\Scripts\python.exe" -c "import openpyxl" 2>nul
if errorlevel 1 (
    echo Installing openpyxl...
    ".venv\Scripts\python.exe" -m pip install -q -r requirements.txt
    if errorlevel 1 (
        echo.
        echo Could not install openpyxl. Check the internet connection and run again
        goto fail
    )
)

rem два файла перетащили на кнопку - сравниваем их, иначе берём два самых свежих из папки "прайсы"
if not "%NEW%"=="" (
    ".venv\Scripts\python.exe" compare.py --by-date "%OLD%" "%NEW%"
) else if not "%OLD%"=="" (
    echo Drop both price files at once: the old one and the new one
) else (
    ".venv\Scripts\python.exe" compare.py --folder
)
echo.
pause
popd
exit /b 0

:fail
echo.
pause
popd
exit /b 1
