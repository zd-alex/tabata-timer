import sys
from cx_Freeze import setup, Executable

# Базовые настройки
build_exe_options = {
    "packages": ["PyQt6", "sys"],
    "excludes": ["tkinter"],
    "include_files": ['main.qml', 'history.log', 'config.ini', 'components'],
    "optimize": 2
}

base = None
if sys.platform == "win32":
    base = "Win32GUI"  # Это отключает консольное окно

setup(
    name="MyApp",
    version="0.1",
    description="My GUI App",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "main.py",
            base=base,
            target_name="tabata-timer.exe",
            icon=None  # Можно указать путь к иконке
        )
    ]
)