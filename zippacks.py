'''
▲
│ ██████╗ ███████╗███████╗ ██████╗██╗   ██╗██████╗ ███████╗
│ ██╔══██╗██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██╔════╝
│ ██║  ██║█████╗  █████╗  ██║     ██║   ██║██████╔╝█████╗  
│ ██║  ██║██╔══╝  ██╔══╝  ██║     ██║   ██║██╔══██╗██╔══╝  
│ ██████╔╝███████╗██║     ╚██████╗╚██████╔╝██████╔╝███████╗
│ ╚═════╝ ╚══════╝╚═╝      ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝
╞═════════════════════════════════════════════════════════►
│ File Name: temp
│ Project: JerermyMap
│ Date: Wed May 29 2024
│ Comment:
▼
'''
from fileutilz import *
import shutil
import glob
import pathlib
import os

__all__ = ["ZipAssets"]

class ZipAssets:
	'''
	zip all folders in directory into a temporary directory
	'''
	def __init__(self, Path: str) -> None:
		self.path = Path
		self.tempDir = Path + "\\temp"
		self.files = glob.glob(f"{Path}/*")
		self.tempFiles = None


	def zipMe(self, Filter: list[str] = None):
		makeFolder(self.tempDir)
		temp = os.getcwd()
		os.chdir(self.tempDir)
		if Filter:
			for FILE, FILE_NAME in zip(self.files, [pathlib.Path(file).name for file in self.files]):
				if FILE_NAME in Filter:
					shutil.make_archive(FILE_NAME, 'zip', FILE)
					print(f"ZIPPED: {FILE_NAME}")
		else:
			for FILE, FILE_NAME in zip(self.files, [pathlib.Path(file).name for file in self.files]):
				shutil.make_archive(FILE_NAME, 'zip', FILE)
				print(f"ZIPPED: {FILE_NAME}")
		self.tempFiles = zip(glob.glob(f"{self.tempDir}/*.zip"), [pathlib.Path(file).name for file in glob.glob(f"{self.tempDir}/*.zip")])
		os.chdir(temp)
	
	def clean(self):
		temp = os.getcwd()
		os.chdir(self.path)
		cleanFolder(self.tempDir)
		os.chdir(temp)