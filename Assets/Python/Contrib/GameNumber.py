## GameNumber (K-Mod-Magnus, written by Claude)
##
## When a single player game starts and the player's name ends in a Roman number ("Magnus Carolus Rex IXX"), the
## player takes the number after the highest one that the saved games with that name have ("Magnus Carolus Rex XXI
## BC-2220.CivBeyondSwordSave" makes it XXII). A name that no saved game has, or whose number is higher than theirs,
## stays. The saved games are those under Saves/single (autosaves and quick saves included).

import os
import re
from CvPythonExtensions import *
import BugPath
import BugUtil

gc = CyGlobalContext()

ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
ROMAN_LETTERS = (("M", 1000), ("CM", 900), ("D", 500), ("CD", 400), ("C", 100), ("XC", 90), ("L", 50), ("XL", 40),
		("X", 10), ("IX", 9), ("V", 5), ("IV", 4), ("I", 1))
# a name, a space and a Roman number at its end
NAME_NUMBER = re.compile(u"^(.*\\S) ([IVXLCDM]+)$", re.UNICODE)

def fromRoman(szNumber):
	"""The value of a Roman number, read from the right: a letter worth less than the biggest one after it is
	subtracted, so IXX is 19 as well as XIX."""
	iTotal = 0
	iBiggest = 0
	for szLetter in reversed(szNumber):
		iValue = ROMAN_VALUES[szLetter]
		if iValue < iBiggest:
			iTotal -= iValue
		else:
			iTotal += iValue
			iBiggest = iValue
	return iTotal

def toRoman(iNumber):
	szNumber = ""
	for (szLetters, iValue) in ROMAN_LETTERS:
		while iNumber >= iValue:
			szNumber += szLetters
			iNumber -= iValue
	return szNumber

def getSaveDir():
	szRoot = BugPath.getRootDir()
	if not szRoot:
		return None
	szDir = os.path.join(szRoot, "Saves", "single")
	try:
		# unicode, so that os.walk gives the files' names in unicode, as the player's name is
		szDir = unicode(szDir, "mbcs")
	except (LookupError, UnicodeError, TypeError):
		pass
	return szDir

def getHighestSavedNumber(szBase, szSaveDir):
	"""The highest Roman number after szBase and a space at the start of a saved game's name, 0 if none."""
	pattern = re.compile(u"^" + re.escape(szBase) + u" ([IVXLCDM]+)(?![A-Za-z])", re.UNICODE)
	iHighest = 0
	for (szDir, dirNames, fileNames) in os.walk(szSaveDir):
		for szFile in fileNames:
			match = pattern.match(szFile)
			if match:
				iHighest = max(iHighest, fromRoman(match.group(1)))
	return iHighest

def onGameStart(argsList):
	game = CyGame()
	if game.isGameMultiPlayer():
		return
	player = gc.getPlayer(game.getActivePlayer())
	match = NAME_NUMBER.match(player.getName())
	if not match:
		return
	szBase = match.group(1)
	iNumber = fromRoman(match.group(2))
	szSaveDir = getSaveDir()
	if not szSaveDir or not os.path.isdir(szSaveDir):
		return
	iHighest = getHighestSavedNumber(szBase, szSaveDir)
	if iHighest >= iNumber:
		szName = u"%s %s" % (szBase, toRoman(iHighest + 1))
		BugUtil.debug("GameNumber - %s becomes %s" % (player.getName(), szName))
		player.setName(szName)
