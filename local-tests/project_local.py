"""Focused source checks; no Qt build required."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'src/project'
UI = ROOT / 'qml/MuseScore/Project'


def source(name):
    return (ROOT / 'internal' / (name + '.cpp')).read_text()


class LocalProject(unittest.TestCase):
    def test_open(self):
        code = source('projectactionscontroller')
        for token in ['file.url.isLocalFile()', 'Err::UnsupportedUrl', 'doOpenProject(actualPath, displayNameOverride)', 'selectScoreOpeningFile()']:
            self.assertIn(token, code)
        self.assertFalse(any(t in code for t in ['openMuseScoreUrl', 'downloadScore', 'authorization()', 'open-score']))

    def test_save(self):
        code = source('projectactionscontroller') + source('opensaveprojectscenario')
        self.assertFalse(any(t in code for t in ['SaveLocationType::Cloud', 'askCloudLocation', 'askSaveLocationType', 'uploadScore', 'uploadAudio', 'authorization()']))
        for token in ['askLocalPath(', 'SaveMode::SaveCopy', 'SaveMode::SaveSelection', 'SaveMode::SaveAs', 'saveProjectLocally(', 'canSaveProject()', 'project->save(']:
            self.assertIn(token, code)

    def test_actions(self):
        for name in ['projectactionscontroller', 'projectuiactions']:
            code = source(name)
            for action in ['file-save-to-cloud', 'file-publish', 'file-share-audio', 'file-convert-to-score']:
                self.assertFalse(action in code, action)
            for action in ['file-open', 'file-save', 'file-export', 'print']:
                self.assertIn('"' + action + '"', code)

    def test_dialogs(self):
        module = (ROOT / 'projectmodule.cpp').read_text()
        for route in ['asksavelocationtype', 'savetocloud', 'alsoshareaudiocom', 'upload/', 'convert/', 'deletecloudscore', 'audiogenerationsettings']:
            self.assertFalse('project/' + route in module, route)
        self.assertNotIn('resumeConvert()', module)
        self.assertIn('ExportDialog', module)

    def test_recent_files(self):
        page = (UI / 'ScoresPage.qml').read_text()
        self.assertIn('RecentScoresView', page)
        self.assertFalse(any(t in page for t in ['CloudScoresView', 'online', 'viewOnline', 'convertFileToScore']))
        self.assertNotIn('View online', (UI / 'internal/ScoresPage/ScoreItemMenuButton.qml').read_text())

    def test_cache_and_cancel(self):
        code = source('projectactionscontroller')
        self.assertIn('!project->isNewlyCreated() && !project->isCloudProject()', code)
        self.assertIn('response.ret && saveProjectAt(response.val, saveMode)', code)
        self.assertIn('info.name = displayNameOverride', code)
        self.assertIn('Ret::Code::Cancel', source('opensaveprojectscenario'))
        recent = (UI / 'internal/ScoresPage/recentscoresmodel.cpp').read_text()
        self.assertNotIn('cloudScoreIdFromPath', recent)
        self.assertIn('obj[IS_CLOUD_KEY] = false', recent)

    def test_local_export(self):
        code = source('exportprojectscenario')
        self.assertIn('selectSavingFileSync', code)
        self.assertIn('writer->write(', code)
        self.assertIn('writer->writeList(', code)
        for path in [UI / 'ExportDialog.qml', UI / 'internal/Export/exportdialogmodel.cpp']:
            code += path.read_text()
        self.assertFalse(any(t in code for t in ['authorization()', 'uploadAudio', 'file-share-audio', 'file-publish']))

    def test_packaged_ui(self):
        manifest = (UI / 'CMakeLists.txt').read_text()
        for name in ['AskSaveLocationType', 'SaveToCloud', 'AlsoShareAudioCom', 'UploadProgress', 'ProjectUploaded', 'ConvertFileToScore']:
            self.assertNotIn(name + 'Dialog.qml', manifest)
        module = (ROOT / 'projectmodule.cpp').read_text()
        self.assertNotIn('registerExport<IConvertFileToScoreService>', module)
        self.assertNotIn('registerExport<IDeleteCloudScoreScenario>', module)

    def test_preferences(self):
        code = source('projectconfiguration')
        for method, result in [('shouldAskSaveLocationType', 'false'), ('lastUsedSaveLocationType', 'SaveLocationType::Local'), ('alsoShareAudioCom', 'false'), ('showAlsoShareAudioComDialog', 'false')]:
            body = code.split('ProjectConfiguration::' + method + '() const')[1].split('}')[0]
            self.assertIn('return ' + result + ';', body)


if __name__ == '__main__':
    unittest.main()
