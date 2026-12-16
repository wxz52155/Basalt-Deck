Option Explicit
Dim fso, sh, dir, pyw, app
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
pyw = dir & "\desktop\runtime\Scripts\pythonw.exe"
app = dir & "\desktop\deck_app.py"
If Not fso.FileExists(pyw) Then
    MsgBox "找不到桌面版运行环境：" & vbCrLf & pyw & vbCrLf & vbCrLf & "请先运行 Setup-Desktop-Runtime.cmd 安装（需要联网，约 190 MB），或改用网页版 Start-BasaltDeck.cmd / 窗口版 BasaltDeck-Window.vbs。", vbExclamation, "Basalt Deck 桌面版"
    WScript.Quit 1
End If
sh.CurrentDirectory = dir
sh.Run """" & pyw & """ """ & app & """", 0, False
