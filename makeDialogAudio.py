'''
▲
│ ██████╗ ███████╗███████╗ ██████╗██╗   ██╗██████╗ ███████╗
│ ██╔══██╗██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██╔════╝
│ ██║  ██║█████╗  █████╗  ██║     ██║   ██║██████╔╝█████╗  
│ ██║  ██║██╔══╝  ██╔══╝  ██║     ██║   ██║██╔══██╗██╔══╝  
│ ██████╔╝███████╗██║     ╚██████╗╚██████╔╝██████╔╝███████╗
│ ╚═════╝ ╚══════╝╚═╝      ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝
╞═════════════════════════════════════════════════════════►
│ File Name: AudioLoop
│ Project: JerermyMap
│ Date: Mon May 27 2024
│ Comment: takes audio files (mp3, wav, etc.) and converts them to MC functions for looping
▼
'''
import Directories
from pydub import AudioSegment
from glob import glob
from math import ceil
from fileutilz import *
from pathlib import Path
import time
import json
import threading


# structure of playsound cmd
# jm.cutscene.dir.to.script.scriptname.lineNumber

NAMESPACE 		= "jm"
PROJECT 		= "cutscene"
PATH 			= f"{NAMESPACE}.{PROJECT}"

ASSETS 			= f"{Directories.RP_FOLDER}/assets/{PROJECT}"



AUDIO_IN 		= "./DialogAudio"
AUDIO_OUT 		= f"{ASSETS}/sounds/{PATH.replace('.', '/')}"
SOUNDS_FILE 	= f"{ASSETS}/sounds.json"
SOUNDS_JSON 	= {}

AUDIO_PATH = lambda audio_name: f"{str(Path(f"{AUDIO_OUT}/{audio_name.parent}").relative_to(r"G:\MultiMC\instances\JeremyMapDev\.minecraft\resourcepacks\resourcepack\assets\cutscene\sounds")).replace("\\", ".")}.{audio_name.stem}"


def main() -> None:
	audio_files_paths = [Path(file) for file in glob(f"{AUDIO_IN}/**/*.ogg", recursive=True)]
	audio_file_list: dict[Path|AudioSegment] = {file.relative_to(AUDIO_IN):AudioSegment.from_file(file) for file in audio_files_paths}

	print("----- FOUND CUTSCENE AUDIO -----")
	for name in audio_file_list.keys():
		print(f"found -> {name}")
	print("--------------------------------")

	setupResourcepack(audio_file_list)

	while True:
		if not threading.active_count() > 1:
			break





def setupResourcepack(audio_file_list: dict) -> None:

	print("Making Resourcepack...")

	makeFolder(AUDIO_OUT)
	cleanFile(SOUNDS_FILE)
	filesToBeMade = []
	audio_name: Path
	for audio_name, _ in audio_file_list.items():
		if (str(audio_name.parent) != "."):
			filesToBeMade.append(f"{AUDIO_OUT}/{audio_name.parent}")

	for folder in list(set(filesToBeMade)):
		print(folder)
		makeFolder(folder)

	time.sleep(1)

	count = 0
	for audio_name, audio_file in audio_file_list.items():
		
		audio_ticks = ceil(len(audio_file)/50)
		print(f"{audio_name} is {audio_ticks} ticks long")

		makeAudioObject(audio_name, audio_ticks >= 200)

		count += 1
		audioSaveThread = threading.Thread(None, exportAudio, f"THREAD{count}", [audio_file, audio_name])
		audioSaveThread.start()
		
		
	audio_data = json.dumps(SOUNDS_JSON, indent=4)

	makeFile(SOUNDS_FILE, audio_data)
		


def exportAudio(audio_file: AudioSegment, audio_name: str) -> None:
	audio_file.export(f"{AUDIO_OUT}/{audio_name}", format="ogg")
	print(f"saved \"{audio_name}\".")


def makeAudioObject(name: Path, stream: bool) -> None:
	global SOUNDS_JSON
	small_audio = {
		f"{AUDIO_PATH(name)}":{
			"sounds":[
				f"{PROJECT}:{AUDIO_PATH(name).replace(".","/")}"
			]
		}
	}


	large_audio = {
		f"{AUDIO_PATH(name)}":{
			"sounds":[
				{
					"name":f"{PROJECT}:{AUDIO_PATH(name).replace(".","/")}",
					"stream": True
				}
			]
		}
	}

	if stream:
		SOUNDS_JSON |= large_audio
	else:
		SOUNDS_JSON |= small_audio


if __name__ == "__main__":
	main()