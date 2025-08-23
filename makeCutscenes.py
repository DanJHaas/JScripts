'''
▲
│ ██████╗ ███████╗███████╗ ██████╗██╗   ██╗██████╗ ███████╗
│ ██╔══██╗██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██╔════╝
│ ██║  ██║█████╗  █████╗  ██║     ██║   ██║██████╔╝█████╗  
│ ██║  ██║██╔══╝  ██╔══╝  ██║     ██║   ██║██╔══██╗██╔══╝  
│ ██████╔╝███████╗██║     ╚██████╗╚██████╔╝██████╔╝███████╗
│ ╚═════╝ ╚══════╝╚═╝      ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝
╞═════════════════════════════════════════════════════════►
│ File Name: makedialog
│ Project: JerermyMap
│ Date: Sun Jul 21 2024
│ Comment:
▼
'''

"""
~~~ docs ~~~

!speed <time(s|t)>
!force <x y z> <distance> <direction>
!actor <name> <x y z> <villager_type> <north|south|east|west>
### TODO ### !lookat <all|name> <x y z>
!pause <time(s|t)>
!exitunseen <distance>
!function <function_name>
/command

~~~~~~~~~~~~

~~~ info ~~~

direction = [
	north,
	south,
	east,
	west
]

villager_type = [
	none,
	armorer,
	butcher,
	cartographer,
	cleric,
	farmer,
	fisherman,
	fletcher,
	leatherworker,
	librarian,
	mason,
	nitwit,
	shepherd,
	toolsmith,
	weaponsmith
]

~~~~~~~~~~~~


"""

import glob
import math
from enum import Enum
from pathlib import Path
from fileutilz import *
from pydub import AudioSegment


scene_counter = 0
DP_DIR = r"G:\MultiMC\instances\JeremyMapDev\.minecraft\saves\DevMolment\datapacks\JDev\data\cutscene"
CMDS_DIR = DP_DIR + r"\function"

class Text:
	def __init__(self, text: str, time: int, audioPath: str):
		self.time = time
		line = text.split(":", 1)
		self.name: str = line[0]

		if self.name.__contains__(","):
			name, nick = self.name.split(",")
			self.nickname: str = nick
			self.name = name
		else:
			self.nickname = self.name

		self.name = self.name.lower()
		self.tag: str = self.name.replace(" ", "_")
		self.text: str = line[1]
		self.length: int = math.ceil(len(self.text)/30)
		self.processedText = self.processText()
		if self.name == "player":
			self.output = f'execute if score dialog cutscene matches {scene_counter} as @r[gamemode=adventure] if score timer cutscene matches {self.time} run tellraw @a ["<",{{"selector":"@s","color":"red"}},">", {self.processedText[0]}]\n'
		else:
			self.output = "".join([
				f'execute if score dialog cutscene matches {scene_counter} if score timer cutscene matches {self.time} as @e[tag=dialog] at @s run tp @s ~ ~{self.length*0.3} ~\n',
				f'execute if score dialog cutscene matches {scene_counter} if score timer cutscene matches {self.time} run tellraw @a ["<",{{"text":"{self.nickname}","color":"yellow"}},">", {self.processedText[0]}]\n',
				f"execute if score dialog cutscene matches {scene_counter} at @e[tag={self.tag}, limit=1] if score timer cutscene matches {self.time} run summon text_display ~ ~2.5 ~ {{Tags:[\"dialog\"],billboard:\"center\",brightness:{{sky:15,block:15}},text:[\"<\",{{\"color\":\"yellow\",\"text\":\"{self.nickname}\"}},\">\",\" {self.processedText[1]}\"]}}\n",
				# f"execute if score dialog cutscene matches {scene_counter} at @e[tag={self.tag}, limit=1] if score timer cutscene matches {self.time} run playsound minecraft:entity.villager.ambient voice @a ~ ~ ~ 0.7\n",
				f"execute if score dialog cutscene matches {scene_counter} at @e[tag={self.tag}, limit=1] if score timer cutscene matches {self.time} run playsound {audioPath} voice @a ~ ~ ~ 1.0\n"
			])

	def processText(self):
		split = self.text.split()
		display = self.text.strip()
		storage = []
		string = ""
		for word in split:
			if word.__contains__("@"):
				subword = word[2:]
				word = word[0:2]
				display = display.replace(word, "\",{\"text\":\"You\",\"color\":\"red\"},\"")

				if string:
					string += " "
					storage.append(f"\"{string}\",")
					string = ""
				else:
					string += '{"text":" "}, '

				string += f'{{"selector":"{word}","color":"red"}}, {{"text":"{subword}"}}'
				storage.append(f"{string},")
				string = ""
			else:
				string += " " + word

		string = "".join(storage) + f"\"{string}\"," + "\"\\n\""
		# display = display.replace("'", "\\'")
		return [string, display]
			
				


class CmdType:
	FORCE = 1
	ACTOR = 2
	PAUSE = 3
	SPEED = 4
	EXITUNSEEN = 5
	FUNCTION = 6
	PURECOMMAND = 7

class Command:
	def __init__(self, command: str, time: int):
		self.time = time
		self.cmd: str = command
		self.istimed = False
		self.type = None
		self.output = self.getCommand()
	

	def getCommand(self) -> str:

		if self.cmd[0] == "/":
			self.type = CmdType.PURECOMMAND
			command = f"execute if score timer cutscene matches {self.time} run {self.cmd[1:]}"
			return command

		match(self.cmd.split()):
			case ["!force", x, y, z, distance, direction]:
				self.type = CmdType.FORCE
				match(direction.lower()):
					case "north":
						direction = "180.0"
					case "south":
						direction = "0.0"
					case "east":
						direction = "-90.0"
					case "west":
						direction = "90.0"
					case _:
						direction = "180.0"

				return f"execute at @e[tag=actors] as @a[gamemode=adventure] unless score timer cutscene matches 1 if entity @s[distance={distance}..] positioned {int(x)+1}.5 {int(y)} {int(z)+1}.5 run tp @s ~ ~ ~ {direction} ~\n"

			case ["!actor", name, x, y, z, type, direction]:
				self.type = CmdType.ACTOR
				match(direction.lower()):
					case "north":
						direction = "180.0"
					case "south":
						direction = "0.0"
					case "east":
						direction = "-90.0"
					case "west":
						direction = "90.0"
					case _:
						direction = "180.0"

				return f'execute if score dialog cutscene matches 0 if score timer cutscene matches 0 run summon villager {int(x)+1 if int(x) < 0 else int(x)}.5 {y} {int(z)+1 if int(z) < 0 else int(z)}.5 {{Silent:1b,Invulnerable:1b,Rotation:[{direction}f,0.0f],Tags:["{name.lower()}","actors"],CustomName:{{text:"{name.capitalize()}"}},NoAI:1b,VillagerData:{{profession:"minecraft:{type}",type:"minecraft:plains"}},Offers:{{}}}}'

			case ["!pause", time]:
				self.type = CmdType.PAUSE
				
				if time.__contains__("t"):
					time = float(time[:-1])
					time = math.ceil(time)
				else:
					time = float(time[:-1])
					time = math.ceil(time*20)

				return f"execute if score timer cutscene matches {self.time+1} if score delay cutscene matches 0 run scoreboard players set delay cutscene {time}\n"
			
			case ["!speed", time]:
				self.type = CmdType.SPEED
				
				if time.__contains__("t"):
					time = float(time[:-1])
					time = math.ceil(time)
				else:
					time = float(time[:-1])
					time = math.ceil(time*20)

				return time

			case ["!exitunseen", distance]:
				self.type = CmdType.EXITUNSEEN
				return f"execute at @e[tag=actors] if score timer cutscene matches 0 if entity @p[distance=..{distance}] run scoreboard players set timer cutscene 1"
			
			case ["!function", function_name]:
				self.type = CmdType.FUNCTION
				return f"execute if score timer cutscene matches {self.time} run function {function_name}"

			case [a]:
				raise TypeError(f"Invalid Command ({a})!")


class Scene:
	def __init__(self, scene: Path):
		

		self.dialog = scene_counter
		self.scenePath = scene
		self.mcSoundPath = lambda lineNum: f"cutscene:jm.cutscene.{str(self.scenePath.relative_to("dialog"))[:-4].replace("\\",".")}.{lineNum}"
		self.mcSndError = "cutscene:jm.cutscene.error"
		self.soundFile = lambda lineNum: f"DialogAudio\\{str(self.scenePath.relative_to("dialog"))[:-4]}\\{lineNum}.ogg"
		self.trackTimes = []
		self.trackTotalTime = 0
		self.totalLines = 0
		self.timeAdjust = False
		self.textTime = 80
		self.sceneScript = []
		self.sceneComp = []
		self.sceneOrdered = []
		self.openScene()
		self.processAudio()
		self.sceneLength = self.trackTotalTime + (self.textTime * self.totalLines) 
		self.parseScene()
		self.makeScene()
		self.appendTick()


	def processAudio(self) -> None:

		for lineNum in range(1,self.totalLines+1):
			try:
				audioFileData = AudioSegment.from_file(self.soundFile(lineNum))
				audio_ticks = math.ceil(len(audioFileData)/50)
				self.trackTimes.append(audio_ticks)
			except FileNotFoundError as e:
				# error.ogg is 25 ticks
				self.trackTimes.append(25)

		self.trackTotalTime = sum(self.trackTimes)

	def parseScene(self) -> None:
		textLineCount = self.totalLines
		TotalTime = self.trackTotalTime + (self.textTime * textLineCount)
		for line in self.sceneScript:


			if (line[0] == "!" or line[0] == "/"):
				self.sceneComp.append(Command(line, TotalTime))

			else:

				lineNum = self.totalLines - textLineCount + 1
				sound = Path(self.soundFile(lineNum))

				if sound.exists():
					self.sceneComp.append(Text(line, TotalTime, self.mcSoundPath(lineNum)))
				else:
					self.sceneComp.append(Text(line, TotalTime, self.mcSndError))
				

				TotalTime -= (self.textTime) + self.trackTimes[lineNum-1]
				textLineCount -= 1
			

	def openScene(self):
		with open(self.scenePath, "r") as f:
			for line in f.readlines():
				if line.strip():
					if line[0] == "#":
						# ignore comments
						continue

					if not (line[0] == "!" or line[0] == "/"):
						self.totalLines += 1
					else:
						if (speed := self.find(CmdType.SPEED)) and not self.timeAdjust:
							self.timeAdjust = True
							self.textTime = speed[0].output

					self.sceneScript.append(line)

	def find(self, cmdtype: CmdType) -> list[Command]:
		temp = []
		for entry in self.sceneComp:
			if isinstance(entry, Command):
				if entry.type == cmdtype:
					temp.append(entry)
		return temp

	def order(self, cmdtype: CmdType, cls = Command):
		
		if cls == "Text":
			for entry in self.sceneComp:
				if isinstance(entry, Command):
					if entry.type == cmdtype:
						self.sceneOrdered.append(entry)

				if isinstance(entry, Text):
					self.sceneOrdered.append(entry)
		else:
			for entry in self.sceneComp:
				if isinstance(entry, Command):
					if entry.type == cmdtype:
						self.sceneOrdered.append(entry)
				


	def makeScene(self):


		self.order(CmdType.FORCE)
		self.order(CmdType.ACTOR)
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run scoreboard players set dialog cutscene {self.dialog}")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run scoreboard players set timer cutscene {self.sceneLength+2}")
		self.sceneOrdered.append(f"execute unless score timer cutscene matches 0 if score dialog cutscene matches {self.dialog} if score delay cutscene matches 0 run scoreboard players remove timer cutscene 1\n")

		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run kill @e[tag=dialog]")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run tp @e[tag=actors] ~ ~-200 ~")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run kill @e[tag=actors]")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run scoreboard players set dialog cutscene 0\n")
		self.order(CmdType.PURECOMMAND)
		self.order(CmdType.FUNCTION)
		self.order(CmdType.EXITUNSEEN)
		self.order(CmdType.PAUSE, "Text")
		self.sceneOrdered.append("execute unless score delay cutscene matches 0 run scoreboard players remove delay cutscene 1\n")
		self.sceneOrdered.append(f"execute if score timer cutscene matches {self.sceneLength+1} run return 1\n")

		with open(f"{CMDS_DIR}\\scripts\\{str(self.scenePath.relative_to("dialog").parent).lower()}\\{self.scenePath.name.replace(".txt", ".mcfunction")}", "w") as f:
			for line in self.sceneOrdered:
				if isinstance(line, str):
					f.write(line + "\n")
				else:
					f.write(line.output + "\n")
		
	def appendTick(self):
		with open(CMDS_DIR + "\\tick.mcfunction", "a") as f:
			f.write(f"execute if score dialog cutscene matches {scene_counter} run " + f"function cutscene:scripts/{str(self.scenePath.relative_to("dialog").parent).lower()}/{self.scenePath.name.replace(".txt", "")}\n")


def getScenes() -> list[Path]:
	scenes = glob.glob("dialog/**", recursive=True)
	paths = [Path(path) for path in scenes if ".txt" in path]
	return paths


if __name__ == "__main__":
	cleanFolder(CMDS_DIR)
	makeFolder(CMDS_DIR + "\\scripts")
	scenes = getScenes()
	makeFile(CMDS_DIR + "\\tick.mcfunction")


	for scene in scenes:
		makeFolder(f"{CMDS_DIR}\\scripts\\{str(scene.relative_to("dialog").parent).lower()}")

	for scene in scenes:
		scene_counter += 1
		Scene(scene)
	
	LOAD = [
		"kill @e[tag=dialog]",
		"tp @e[tag=actors] ~ ~-200 ~",
		"scoreboard objectives add cutscene dummy",
		"scoreboard players add timer cutscene 0",
		"scoreboard players add dialog cutscene 0",
		"scoreboard players add delay cutscene 0"
	]

	makeFile(CMDS_DIR + "\\load.mcfunction", "\n".join(LOAD))




'''

TODO: 
direction = [
north,
south,
east,
west
]
direction should use the rotate command to allow a villager to look at a specific place











'''