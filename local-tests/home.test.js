const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const read = file => fs.readFileSync(path.join(__dirname, '..', 'src', file), 'utf8');
const dir = 'appshell/qml/MuseScore/AppShell/HomePage/';
const project = 'project/qml/MuseScore/Project/';
const home = read(dir + 'HomePage.qml');
const menu = read(dir + 'HomeMenu.qml');

test('Home exposes only local destinations and no service-backed pages', () => {
    assert.deepEqual([...menu.matchAll(/"name": "(\w+)"/g)].map(m => m[1]), ['scores', 'extensions', 'musesounds']);
    assert.doesNotMatch(home + menu, /Muse\.(Cloud|Learn)|Account|LearnPage|MuseSoundsPage|\bScoresPage\s*\{|Hub|Promo|Feed|online|subSection/i);
    assert.match(home, /PluginsPage\s*\{/);
    assert.match(read(dir + 'PluginsPage.qml'), /pluginsPage\.reloadPlugins\(\)/);
    assert.match(home, /SoundProfilesModel\s*\{/);
    assert.match(home, /defaultProjectsProfile\s*=/);
});

test('old links cannot select removed pages or leave stale selection', () => {
    const body = home.match(/function setCurrentCentral\(name\) \{([\s\S]*?)\n    \}/)[1];
    const route = new Function('root', 'name', 'scoresComp', 'extensionsComp', 'museSoundsComp', body);
    for (const [name, expected] of Object.entries({ scores: 'scores', extensions: 'extensions', plugins: 'extensions', musesounds: 'musesounds', account: 'scores', learn: 'scores', unknown: 'scores' })) {
        const root = { section: 'extensions', central: 'extensions' };
        route(root, name, 'scores', 'extensions', 'musesounds');
        assert.deepEqual(root, { section: expected, central: expected });
    }
});

test('local score controls retain new/template wizard, open and searchable recents', () => {
    for (const call of ['createNewScore', 'openOther', 'openScore', 'revealInFileBrowser', 'removeRecentScore', 'loadLocal']) {
        assert.ok(home.includes('.' + call), call);
    }
    assert.match(home, /ScoresGridView\s*\{/);
    assert.match(home, /ScoresListView\s*\{/);
    assert.match(home, /searchField\.searchText/);
    assert.match(read(project + 'internal/ScoresPage/scorespagemodel.cpp'), /createNewScore\(\)\s*\{\s*dispatcher\(\)->dispatch\("file-new"\)/);
    assert.match(read(project + 'NewScoreDialog.qml'), /ChooseInstrumentsAndTemplatesPage/);
});

test('local recent model excludes cached scores on initial load and live changes', () => {
    const base = project + 'internal/ScoresPage/recentscoresmodel';
    assert.match(read(base + '.h'), /Q_INVOKABLE void loadLocal\(\)/);
    const cpp = read(base + '.cpp');
    assert.match(cpp, /if \(m_localOnly && configuration\(\)->isCloudProject\(file.path\)\)\s*\{\s*continue;/);
    assert.match(cpp, /if \(m_localOnly\)\s*\{\s*reloadRecentScores\(\);\s*return;[\s\S]*?prependItem\(prepended->file\)/);
});
