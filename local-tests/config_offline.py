"""Exercise the real CMake options and generated configuration without Qt or dependency fetches."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REMOTE = ('MUSE_MODULE_CLOUD MUSE_MODULE_CLOUD_MUSESCORECOM MUSE_MODULE_NETWORK '
          'MUSE_MODULE_LEARN MUSE_MODULE_UPDATE MUE_BUILD_MUSESOUNDS_MODULE')
LOCAL = ('MUE_BUILD_PROJECT_MODULE MUE_BUILD_NOTATION_MODULE MUE_BUILD_PLAYBACK_MODULE '
         'MUSE_MODULE_AUDIO MUSE_MODULE_AUDIOPLUGINS MUSE_MODULE_MUSESAMPLER MUSE_MODULE_EXTENSIONS '
         'MUSE_MODULE_MIDI MUSE_MODULE_MIDIREMOTE MUSE_MODULE_LANGUAGES MUE_INSTALL_SOUNDFONT '
         'MUSE_MODULE_CLOUD_QML MUSE_MODULE_LEARN_QML MUE_BUILD_MUSESOUNDS_QML QT_ADD_WEBSOCKET')

# Run just the option declarations and SetupConfigure, with platform probing suppressed.
root = (ROOT / 'CMakeLists.txt').read_text()
options = root[root.index('set(MUSESCORE_BUILD_CONFIGURATION'):root.index('if(EXISTS "${CMAKE_CURRENT_LIST_DIR}/SetupConfigure.local.cmake')]
with tempfile.TemporaryDirectory(dir=ROOT / 'local-tests') as tmp:
    src = Path(tmp)
    (src / 'GetPlatformInfo.cmake').touch()
    (src / 'CMakeLists.txt').write_text(f'''cmake_minimum_required(VERSION 3.22)
project(ConfigTest NONE)
set(MUSE_FRAMEWORK_SRC_PATH "{ROOT.as_posix()}/src/framework")
set(CMAKE_MODULE_PATH "${{CMAKE_CURRENT_SOURCE_DIR}}" "{ROOT.as_posix()}" "{ROOT.as_posix()}/buildscripts/cmake" "${{MUSE_FRAMEWORK_SRC_PATH}}/cmake")
{options}
include(SetupConfigure)
foreach(flag IN LISTS expect_on)
    if(NOT ${{flag}})
        message(FATAL_ERROR "Expected ${{flag}} ON")
    endif()
endforeach()
foreach(flag IN LISTS expect_off)
    if(${{flag}})
        message(FATAL_ERROR "Expected ${{flag}} OFF")
    endif()
endforeach()
''')

    def check(on, off, *args):
        subprocess.run(['cmake', '-S', tmp, '-B', str(src / 'build'),
                        '-Dexpect_on=' + ';'.join(on.split()), '-Dexpect_off=' + ';'.join(off.split()), *args], check=True)

    blocked = (REMOTE + ' MUSE_MODULE_DIAGNOSTICS_CRASHPAD_CLIENT MUSE_MODULE_DIAGNOSTICS_CRASHREPORT_URL '
               'MUSE_MODULE_NETWORK_WEBSOCKET MUSESCORE_ALLOW_UPDATE_ON_PRERELEASE MUE_BUILD_MUSESOUNDS_TESTS '
               'MUSE_MODULE_UPDATE_QML MUSE_MODULE_NETWORK_API MUSE_MODULE_CLOUD_TESTS')
    check(LOCAL + ' MUE_OFFLINE MUE_DOWNLOAD_SOUNDFONT', blocked)
    header = (src / 'build/muse_framework_config.h').read_text()
    for module in ('CLOUD', 'LEARN', 'UPDATE', 'NETWORK', 'DIAGNOSTICS_CRASHPAD_CLIENT'):
        assert f'#define MUSE_MODULE_{module} 1' not in header
    assert '#define MUSE_MODULE_MUSESAMPLER 1' in header
    check(LOCAL + ' MUE_OFFLINE MUSE_MODULE_VST', blocked, '-DMUSE_MODULE_VST=ON')
    check(LOCAL + ' MUE_OFFLINE', blocked, '-DMUSE_APP_BUILD_MODE=testing',
          *(f'-D{x}=ON' for x in REMOTE.split()), '-DMUSE_MODULE_DIAGNOSTICS_CRASHPAD_CLIENT=ON',
          '-DMUSE_MODULE_DIAGNOSTICS_CRASHREPORT_URL=https://invalid.example', '-DMUSE_MODULE_NETWORK_WEBSOCKET=ON')
    check(REMOTE, 'MUE_OFFLINE', '-DMUE_OFFLINE=OFF')
    check(LOCAL, blocked, '-DMUE_OFFLINE=ON', '-DMUSESCORE_BUILD_CONFIGURATION=app-portable')
    check('', 'QT_ADD_WEBSOCKET MUSE_MODULE_NETWORK', '-DMUSESCORE_BUILD_CONFIGURATION=app-web')

# ScoresPage is loaded even for local files. All of its cloud handlers need signals.
stubs = ROOT / 'src/framework/stubs'
page = (ROOT / 'src/project/qml/MuseScore/Project/ScoresPage.qml').read_text()
view = page.split('CloudScoresView {', 1)[1].split('Connections {', 1)[0]
cloud = (stubs / 'cloud/qml/Muse/Cloud/CloudScoresView.qml').read_text()
for handler in re.findall(r'on(\w+Requested):', view):
    assert f'signal {handler[0].lower()}{handler[1:]}(' in cloud, handler
assert 'function refresh(' in cloud
assert 'property string section' in (stubs / 'learn/qml/Muse/Learn/LearnPage.qml').read_text()
exports = (stubs / 'cloud/cloudstubmodule.cpp').read_text()
for service in ('IAuthorizationService', 'IMuseScoreComService', 'IAudioComService'):
    assert f'registerExport<{service}>' in exports
