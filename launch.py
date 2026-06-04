"""Quick launcher - run with: python3 launch.py"""
import os, sys, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py",
                "--server.port", "8501", "--browser.gatherUsageStats", "false"])
