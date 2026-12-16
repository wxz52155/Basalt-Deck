Option Explicit
' Basalt Deck window launcher: runs BasaltDeck-Window.cmd with a hidden console.
Dim sh, fso, dir
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
sh.Run """" & dir & "\BasaltDeck-Window.cmd""", 0, False
