# agent_server.py
# Placeholder for agent server code (to be ported from the original Tkinter version if needed)

import subprocess
import os

SUBPROCESS_FLAGS = 0
if os.name == "nt":
    SUBPROCESS_FLAGS = subprocess.CREATE_NO_WINDOW

# Implement agent server logic here if required for remote diagnostics.
# When you call subprocess.Popen, subprocess.run, or subprocess.check_output, add creationflags=SUBPROCESS_FLAGS
# Example:
# result = subprocess.check_output(cmd, creationflags=SUBPROCESS_FLAGS, ...)
