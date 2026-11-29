"""Install UI dependency locally, then launch on loopback only."""
from pathlib import Path
import os
import subprocess
import venv

project = Path(__file__).resolve().parents[1]
os.chdir(project)
python = project / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
if not python.exists():
    venv.EnvBuilder(with_pip=True).create(project / '.venv')
subprocess.run([str(python), '-m', 'pip', 'install', '-r', 'requirements-ui.txt'], check=True)
subprocess.run([str(python), '-m', 'streamlit', 'run', 'app.py', '--server.address', '127.0.0.1',
                '--browser.gatherUsageStats', 'false'], check=True)
