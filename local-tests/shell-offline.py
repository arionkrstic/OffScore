"""Run with python3 local-tests/shell-offline.py; no Qt or build required."""
from pathlib import Path
import re
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src'
APP = SRC / 'appshell'
QML = APP / 'qml/MuseScore/AppShell'
PREF = SRC / 'preferences/qml/MuseScore/Preferences'


class ShellOffline(unittest.TestCase):
    def test_menu(self):
        menu = (QML / 'appmenumodel.cpp').read_text()
        for code in ('file-save', 'file-save-as', 'file-save-selection', 'file-export',
                     'manage-plugins', 'musesampler-reload', 'print'):
            self.assertIn(f'"{code}"', menu)
        self.assertNotRegex(menu, r'file-(save-to-cloud|publish|share-audio|convert-to-score)|check-update|online-handbook|ask-help|clear-online-sounds-cache')

    def test_startup(self):
        startup = (APP / 'internal/startupscenario.cpp').read_text()
        for token in ('updatePluginsRegistry()', 'FIRST_LAUNCH_SETUP_URI', 'restoreLastSession()', 'file-new'):
            self.assertIn(token, startup)
        self.assertNotRegex(startup, r'UpdateScenario|SamplerStatus|WELCOME_DIALOG')
        setup = QML / 'FirstLaunchSetup'
        self.assertIn('ThemesPage {', (setup / 'FirstLaunchSetupDialog.qml').read_text())
        self.assertIn('setHasCompletedFirstLaunchSetup(true)', (setup / 'firstlaunchsetupmodel.cpp').read_text())
        self.assertNotRegex((APP / 'appshellmodule.cpp').read_text(), r'musescore://(publish|welcomedialog|notation/review)')

    def test_registered_files(self):
        for root in (APP, QML, PREF):
            manifest = (root / 'CMakeLists.txt').read_text()
            for name in re.findall(r'^\s*([\w./-]+\.(?:qml|cpp|h|png|gif|svg))\s*$', manifest, re.M):
                if not name.startswith('HomePage/'):
                    self.assertTrue((root / name).is_file(), name)
        self.assertIn('SavePreferencesPage.qml', (PREF / 'CMakeLists.txt').read_text())
        self.assertIn('savepreferencesmodel.cpp', (PREF / 'CMakeLists.txt').read_text())

    def test_shell_surfaces(self):
        for root in (QML, APP / 'internal', PREF):
            for path in root.rglob('*'):
                if 'HomePage' in path.parts or path.suffix not in ('.qml', '.cpp', '.h', '.txt'):
                    continue
                hits = re.findall(
                    r'openUrl|musehub|musescore://publish|PublishPage|WelcomeDialog|online[-_ ]?sounds|'
                    r'alsoShareAudioCom|SaveToCloud|automaticUpdateSection|checkUpdateForCurrentLanguage|'
                    r'convertFileToScoreScenario|ReviewScoreQualityPanel|NotationReviewPage|<a href|IUpdateConfiguration|languagesService\(\)->update\(',
                    path.read_text(), re.I)
                with self.subTest(path=path.relative_to(SRC)):
                    self.assertFalse(hits, hits[:3])

    def test_local_controls(self):
        prefs = ''.join(p.read_text() for p in PREF.glob('*.qml'))
        for token in ('autoSaveInterval', 'currentLanguageCode', 'AudioMidiPreferencesModel'):
            self.assertIn(token, prefs)
        advanced = (PREF / 'advancedpreferencesmodel.cpp').read_text()
        self.assertIn('!= "musesounds/checkForUpdate"', advanced)
        controller = (APP / 'internal/applicationactioncontroller.cpp').read_text()
        self.assertIn('!url.isLocalFile()', controller)
        for token in ('installExtension(', 'addSoundFont(', 'section=plugins', 'action://undo'):
            self.assertIn(token, controller)


if __name__ == '__main__':
    unittest.main()
