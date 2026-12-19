from pathlib import Path
root = Path(__file__).resolve().parents[1]
for file in ['src/app/main.cpp', 'src/framework/global/internal/baseapplication.cpp', 'src/appshell/qml/MuseScore/AppShell/AboutDialog.qml','src/appshell/qml/MuseScore/AppShell/mainwindowtitleprovider.cpp','src/appshell/qml/MuseScore/AppShell/FirstLaunchSetup/ThemesPage.qml','src/appshell/resources/LoadingScreen.svg','src/importexport/imagesexport/internal/pdfwriter.cpp','local-mcp/server.py','local-mcp/musescore-mcp-websocket.qml']:
    assert 'KrsticScore' in (root/file).read_text(), file
assert 'MuseScore Limited' in (root/'src/appshell/qml/MuseScore/AppShell/AboutDialog.qml').read_text()
assert 'MuseScore: Music Score Editor' not in (root/'src/app/internal/commandlineparser.cpp').read_text()
for f in ['autostart/main.js', 'musescore-mcp-websocket.qml']:
    assert '"MuseScore MCP' not in (root/'local-mcp'/f).read_text()
print('PASS: KrsticScore identity and upstream attribution')
