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

!speed <time(t|s)>
!force <x y z> <distance> <direction>
!actor <name> <x y z> <villager_type> <north|south|east|west>
!cactor <name> <x y z> <north|south|east|west> <entity> <tags>
!rotate <name> <block|angle|entity> <x, y, z | yaw, pitch | entity>
!pause <time(t|s)>
!runat <time(t|s)> <command>
!exitunseen <distance>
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
import json5
import re
from enum import Enum
from pathlib import Path
from fileutilz import *
from pydub import AudioSegment


scene_counter = 0
DP_DIR = r"G:\MultiMC\instances\JeremyMapDev\.minecraft\saves\DevMolment\datapacks\JDev\data\cutscene"
CMDS_DIR = DP_DIR + r"\function"
DEBUG = True

class Text:
	def __init__(self, text: str, time: int, audioPath: str):
		self.time = time
		if ":" not in text: raise SyntaxError(f"No colon joiner for text {text.strip()}")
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

	def processText(self) -> list[str, str]:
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
	
	def __str__(self) -> str:
		return self.output
			
				


class CmdType:
	FORCE = 1
	ACTOR = 2
	PAUSE = 3
	SPEED = 4
	EXITUNSEEN = 5
	PURECOMMAND = 6
	CUSTOMACTOR = 7
	ROTATE = 8
	RUNAT = 9



class Command:
	def __init__(self, command: str, time: int):
		self.time = time
		self.cmd: str = command
		self.istimed = False
		self.type = None
		self.output = self.getCommand()

	def __str__(self) -> str:
		return self.output
	
	def convertTime(self, time: str) -> int:
		try:
			if "s" in time:
				time = float(time[:-1])
				return math.ceil(time*20)
			elif "t" in time:
				time = float(time[:-1])
				return math.ceil(time)
			else:
				time = float(time)
				return math.ceil(time)
		except ValueError as e:
			raise ValueError(f"Invalid time given: {time}")

	def convertDirection(self, direction: str) -> float:
		match(direction.lower()):
			case "north":
				return 180.0
			case "south":
				return 0.0
			case "east":
				return -90.0
			case "west":
				return 90.0
			case _:
				raise ValueError(f"Direction \"{direction}\" is not valid!")
	
	def getCommand(self) -> str:

		if self.cmd[0] == "/":
			self.type = CmdType.PURECOMMAND
			command = f"execute if score timer cutscene matches {self.time} run {self.cmd[1:]}"
			return command

		match(self.cmd.split()):
			case ["!force", x, y, z, distance, direction]:
				self.type = CmdType.FORCE
				direction = self.convertDirection(direction)

				return f"execute at @e[tag=actors] as @a[gamemode=adventure] unless score timer cutscene matches 1 if entity @s[distance={distance}..] positioned {int(x)+1 if int(x) < 0 else int(x)}.5 {y} {int(z)+1 if int(z) < 0 else int(z)}.5 run tp @s ~ ~ ~ {direction} ~\n"

			case ["!actor", name, x, y, z, type, direction]:
				self.type = CmdType.ACTOR
				direction = self.convertDirection(direction)

				return f'execute if score dialog cutscene matches 0 if score timer cutscene matches 0 run summon villager {int(x)+1 if int(x) < 0 else int(x)}.5 {y} {int(z)+1 if int(z) < 0 else int(z)}.5 {{Silent:1b,Invulnerable:1b,Rotation:[{direction}f,0.0f],Tags:["{name.lower()}","actors"],CustomName:{{text:"{name.capitalize()}"}},NoAI:1b,VillagerData:{{profession:"minecraft:{type}",type:"minecraft:plains"}},Offers:{{}}}}'
			
			case ["!cactor", name, x, y, z, direction, entity, *inputTags]:
				self.type = CmdType.CUSTOMACTOR
				direction = self.convertDirection(direction)

				inputTags = " ".join(inputTags)

				inputTags = re.sub(r"([0-9.]+)([a-zA-Z]+)", r"\g<1>", inputTags)
				inputTags = re.sub(r"([a-zA-Z]\;)", r"", inputTags)

				tagsData = json5.loads(inputTags)

				tagsData["Silent"] = 1
				tagsData["Invulnerable"] = 1
				tagsData["NoAI"] = 1
				tagsData["Rotation"] = [direction, 0.0]
				tagsData["CustomNameVisible"] = 1

				if "Tags" in tagsData:
					tagsData["Tags"].extend([f"{name.lower()}","actors"])
				else:
					tagsData["Tags"] = [f"{name.lower()}","actors"]

				if "CustomName" not in tagsData:
					tagsData["CustomName"] = {'text': name}
					
				return f'execute if score dialog cutscene matches 0 if score timer cutscene matches 0 run summon {entity} {int(x)+1 if int(x) < 0 else int(x)}.5 {y} {int(z)+1 if int(z) < 0 else int(z)}.5 {json5.dumps(tagsData)}'

			case ["!pause", time]:
				self.type = CmdType.PAUSE
				
				time = self.convertTime(time)

				return f"execute if score timer cutscene matches {self.time+1} if score delay cutscene matches 0 run scoreboard players set delay cutscene {time}\n"
			
			case ["!speed", time]:
				self.type = CmdType.SPEED
				
				time = self.convertTime(time)

				return time

			case ["!exitunseen", distance]:
				self.type = CmdType.EXITUNSEEN
				return f"execute at @e[tag=actors] if score timer cutscene matches 0 if entity @p[distance=..{float(distance)}] run scoreboard players set timer cutscene 1"
			
			# !rotate <name> <block|angle|entity> <x, y, z | yaw, pitch | entity>
			case ["!rotate", name, *args]:
				self.type = CmdType.ROTATE

				match(args):

					case ["block", x, y, z]:
						return f"execute if score timer cutscene matches {self.time} as @e[tag={name.lower()}] run rotate @s facing {float(x)} {float(y)} {float(z)}"
					
					case ["angle", yaw, pitch]:
						return f"execute if score timer cutscene matches {self.time} as @e[tag={name.lower()}] run rotate @s {float(yaw)} {float(pitch)}"
					
					case ["entity", *entity]:
						return f"execute if score timer cutscene matches {self.time} as @e[tag={name.lower()}] run rotate @s facing entity {" ".join(entity)}"
					
					case _:
						raise ValueError(f"Invalid !rotate argument(s) {args}")


			# !runat <time(t|s)> <command>
			case ["!runat", time, *command]:
				self.type = CmdType.RUNAT

				command[0].replace("/", "")

				time = self.convertTime(time)
					
				return f"execute if score timer cutscene matches {time} if score delay cutscene matches 0 run {" ".join(command)}"

			case [*args]:
				raise ValueError(f"Invalid Command: \"{args[0]}\"")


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
		self.sceneComp: list[Command|Text] = []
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
			except FileNotFoundError:
				audioFileData = AudioSegment.from_file(Path("DialogAudio\\error.ogg"))
			
			audio_ticks = math.ceil(len(audioFileData)/50)
			self.trackTimes.append(audio_ticks)

		self.trackTotalTime = sum(self.trackTimes)

	def parseScene(self) -> None:
		textLineCount = self.totalLines
		TotalTime = self.trackTotalTime + (self.textTime * textLineCount)

		for line in self.sceneScript:


			if (line[0] == "!" or line[0] == "/"):
				try: 
					self.sceneComp.append(Command(line, TotalTime))
				except Exception as e:
					print(f"{e} in << {self.scenePath} @ line {self.sceneScript.index(line) + 1} >>")

			else:

				lineNum = self.totalLines - textLineCount + 1
				sound = Path(self.soundFile(lineNum))

				try:
					self.sceneComp.append(Text(line, TotalTime, self.mcSoundPath(lineNum) if sound.exists() else self.mcSndError))
				except Exception as e:
					print(f"{e} in << {self.scenePath} @ line {self.sceneScript.index(line) + 1} >>")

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

	def orderCommand(self, cmdtype: CmdType = None):
		if cmdtype == None: raise SyntaxError("No Command Type Given!")

		for entry in self.sceneComp:
			if isinstance(entry, Command):
				if entry.type == cmdtype:
					self.sceneOrdered.append(entry)
			
	def orderText(self):
		for entry in self.sceneComp:
			if isinstance(entry, Text):
				self.sceneOrdered.append(entry)

	def makeScene(self):


		self.sceneOrdered.append(f"# Written and Automated By Def_Cube")
		if DEBUG:
			self.sceneOrdered.append(f"# ~~~ Scene Information ~~~")
			self.sceneOrdered.append(f"# Scene Length: {self.sceneLength} ticks")
			self.sceneOrdered.append(f"# Dialog Line Count: {self.totalLines}")
			self.sceneOrdered.append(f"# Text Time: {self.textTime} ticks")
			self.sceneOrdered.append(f"# Track Times: {self.trackTimes} ticks per entry")
			self.sceneOrdered.append(f"# ~~~~~~~~~~~~~~~~~~~~~~~~~")

		self.orderCommand(CmdType.FORCE)
		self.orderCommand(CmdType.ACTOR)
		self.orderCommand(CmdType.CUSTOMACTOR)

		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run scoreboard players set dialog cutscene {self.dialog}")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run scoreboard players set timer cutscene {self.sceneLength + 2}")
		self.sceneOrdered.append(f"execute unless score timer cutscene matches 0 if score dialog cutscene matches {self.dialog} if score delay cutscene matches 0 run scoreboard players remove timer cutscene 1\n")

		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run kill @e[tag=dialog]")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run tp @e[tag=actors] ~ ~-200 ~")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run kill @e[tag=actors]")
		self.sceneOrdered.append(f"execute if score timer cutscene matches 0 run scoreboard players set dialog cutscene 0\n")

		self.orderCommand(CmdType.PURECOMMAND)
		self.orderCommand(CmdType.RUNAT)
		self.orderCommand(CmdType.ROTATE)
		self.orderCommand(CmdType.EXITUNSEEN)
		self.orderCommand(CmdType.PAUSE)
		self.orderText()

		self.sceneOrdered.append("execute unless score delay cutscene matches 0 run scoreboard players remove delay cutscene 1\n")
		self.sceneOrdered.append(f"execute if score timer cutscene matches {self.sceneLength + 1} run return 1\n")

		with open(f"{CMDS_DIR}\\scripts\\{str(self.scenePath.relative_to("dialog").parent).lower()}\\{self.scenePath.name.replace(".txt", ".mcfunction")}", "w") as f:
			for line in self.sceneOrdered:
				f.write(f"{line}\n")
		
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


