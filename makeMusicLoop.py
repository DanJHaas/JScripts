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
from pydub import AudioSegment
from glob import glob
from math import ceil
from fileutilz import *
import os
import json
import threading

INSTANCE_DIR	= "D:/MultiMC/instances/No NBT/.minecraft"
ASSETS 			= f"{INSTANCE_DIR}/resourcepacks/resourcepack/assets/minecraft"
DP_FUNC_DIR 	= f"{INSTANCE_DIR}/saves/Compound Tag Testing/datapacks/datapack/data/loop/function"

NAMESPACE 		= "jm.loop"
AUDIO_IN 		= "./Sounds"
AUDIO_OUT 		= f"{ASSETS}/sounds/{NAMESPACE.replace('.', '/')}"
SOUNDS_FILE 	= f"{ASSETS}/sounds.json"
SOUNDS_JSON 	= {}



def main() -> None:
	audio_files_paths = glob(f"{AUDIO_IN}/*")
	audio_file_list: dict[AudioSegment] = {os.path.basename(file).split(".")[0].lower():AudioSegment.from_file(file) for file in audio_files_paths}

	print("----- FOUND AUDIO -----")
	for name in audio_file_list.keys():
		print(f"found -> {name}")
	print("-----------------------")


	rp_thread = threading.Thread(None, setupResourcepack, "resourcepack", [audio_file_list])
	dp_thread = threading.Thread(None, setupDatapack, "datapack", [audio_file_list])

	rp_thread.start()
	dp_thread.start()
	rp_thread.join()
	dp_thread.join()

	while True:
		if not threading.active_count() > 1:
			break






def setupDatapack(audio_file_list: dict):
	'''
	Scoreboards
	AudioLoop
		-> audioName: [0, 1] 
		-> audioNameTimer: [n, 0]

	'''
	print("Making Datapack...")

	makeFolder(DP_FUNC_DIR)
		
	makeMediaControls(audio_file_list)



def makeMediaControls(audio_file_list: dict[AudioSegment]):
	'''
	start
	PlayOnce
	stop
	tick
	reset
	mainTick
	'''
	
	RESET_DATA = [
		"# Written and Automated by Def_Cube",
		"scoreboard objectives remove AudioLoop",
		"scoreboard objectives add AudioLoop dummy",
	]

	MAIN_TICK_DATA = [
		"# Written and Automated by Def_Cube",
	]

	STOPALL_DATA = [
		"# Written and Automated by Def_Cube",
	]

	for audio_name, audio_file in audio_file_list.items():

		audio_ticks =  ceil(len(audio_file)/50)
		os.mkdir(f"{DP_FUNC_DIR}/{audio_name}")

		RESET_DATA.append(f"scoreboard players set {audio_name} AudioLoop 0")
		RESET_DATA.append(f"scoreboard players set {audio_name}Timer AudioLoop 0")

		MAIN_TICK_DATA.append(f"execute if score {audio_name} AudioLoop matches 1 run function loop:{audio_name}/tick")

		STOPALL_DATA.append(f"stopsound @a voice minecraft:{NAMESPACE}.{audio_name}")
		STOPALL_DATA.append(f"scoreboard players set {audio_name} AudioLoop 0")
		STOPALL_DATA.append(f"scoreboard players set {audio_name}Timer AudioLoop 0")

		START_DATA = [
			"# Written and Automated by Def_Cube",
			f"stopsound @a voice minecraft:{NAMESPACE}.{audio_name}",
			f"scoreboard players set {audio_name} AudioLoop 1",
		]

		STOP_DATA = [
			"# Written and Automated by Def_Cube",
			f"stopsound @a voice minecraft:{NAMESPACE}.{audio_name}",
			f"scoreboard players set {audio_name} AudioLoop 0",
			f"scoreboard players set {audio_name}Timer AudioLoop 0"
		]

		TICK_DATA = [
			"# Written and Automated by Def_Cube",
			f"execute unless score {audio_name}Timer AudioLoop matches 0 run scoreboard players remove {audio_name}Timer AudioLoop 1",
			f"execute if score {audio_name}Timer AudioLoop matches 0 run scoreboard players set {audio_name}Timer AudioLoop {audio_ticks}",
			f"execute as @a at @s if score {audio_name}Timer AudioLoop matches {audio_ticks} run playsound {NAMESPACE}.{audio_name} voice @s ~ ~ ~ 1",
		]

		PLAY_ONCE_DATA = [
			"# Written and Automated by Def_Cube",
			f"playsound {NAMESPACE}.{audio_name} voice @s ~ ~ ~ 1"
		]

		makeFile(f"{DP_FUNC_DIR}/{audio_name}/start.mcfunction", "\n".join(START_DATA))
		makeFile(f"{DP_FUNC_DIR}/{audio_name}/stop.mcfunction", "\n".join(STOP_DATA))
		makeFile(f"{DP_FUNC_DIR}/{audio_name}/tick.mcfunction", "\n".join(TICK_DATA))
		makeFile(f"{DP_FUNC_DIR}/{audio_name}/play_once.mcfunction", "\n".join(PLAY_ONCE_DATA))

	makeFile(f"{DP_FUNC_DIR}/reset.mcfunction", "\n".join(RESET_DATA))
	makeFile(f"{DP_FUNC_DIR}/tick.mcfunction", "\n".join(MAIN_TICK_DATA))
	makeFile(f"{DP_FUNC_DIR}/stopall.mcfunction", "\n".join(STOPALL_DATA))





def setupResourcepack(audio_file_list: dict) -> None:

	print("Making Resourcepack...")

	makeFolder(AUDIO_OUT)
	cleanFile(SOUNDS_FILE)

	for audio_name, audio_file in audio_file_list.items():
		
		audio_ticks = ceil(len(audio_file)/50)
		print(f"{audio_name} is {audio_ticks} ticks long")

		makeAudioObject(audio_name, audio_ticks >= 200)

		audioSaveThread = threading.Thread(None, exportAudio, audio_name, [audio_file, audio_name])
		audioSaveThread.start()
		
		
	audio_data = json.dumps(SOUNDS_JSON, indent=4)

	makeFile(SOUNDS_FILE, audio_data)
		


def exportAudio(audio_file: AudioSegment, audio_name: str) -> None:
	audio_file.export(f"{AUDIO_OUT}/{audio_name}.ogg", format="ogg")
	print(f"saved \"{audio_name}\".")


def makeAudioObject(name: str, stream: bool) -> None:
	global SOUNDS_JSON
	small_audio = {
		f"{NAMESPACE}.{name}":{
			"sounds":[
				f"{NAMESPACE.replace('.', '/')}/{name}"
			]
		}
	}


	large_audio = {
		f"{NAMESPACE}.{name}":{
			"sounds":[
				{
					"name":f"{NAMESPACE.replace('.', '/')}/{name}",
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