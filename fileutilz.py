'''
▲
│ ██████╗ ███████╗███████╗ ██████╗██╗   ██╗██████╗ ███████╗
│ ██╔══██╗██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██╔════╝
│ ██║  ██║█████╗  █████╗  ██║     ██║   ██║██████╔╝█████╗  
│ ██║  ██║██╔══╝  ██╔══╝  ██║     ██║   ██║██╔══██╗██╔══╝  
│ ██████╔╝███████╗██║     ╚██████╗╚██████╔╝██████╔╝███████╗
│ ╚═════╝ ╚══════╝╚═╝      ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝
╞═════════════════════════════════════════════════════════►
│ File Name: fileutilz
│ Project: JerermyMap
│ Date: Tue Jun 18 2024
│ Comment:
▼
'''
import os
import shutil
from pathlib import Path

def makeFolder(DIR_NAME: str) -> None:
	if os.path.exists(DIR_NAME):
		shutil.rmtree(DIR_NAME)
		os.makedirs(DIR_NAME, exist_ok=True)
	else:
		os.makedirs(DIR_NAME, exist_ok=True)
  
def cleanFolder(DIR_NAME: str) -> None:
	if os.path.exists(DIR_NAME):
		shutil.rmtree(DIR_NAME)

def makeFile(FILE_DIR: str, CONTENTS: str = "") -> None:
	with open(FILE_DIR, "w") as file:
		file.write(CONTENTS)


def cleanFile(FILE_NAME: str) -> None:
	if os.path.exists(FILE_NAME):
		os.remove(FILE_NAME)

