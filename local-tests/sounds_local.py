"""Source checks for local-only sound selection. Run with python3 local-tests/sounds_local.py."""
from pathlib import Path
import re
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src'
MIXER = SRC / 'playback/qml/MuseScore/Playback'
SAMPLER = SRC / 'framework/musesampler/internal'


class LocalSounds(unittest.TestCase):
    def test_mixer(self):
        for path in MIXER.glob('*resourceitem.*'):
            with self.subTest(path=path.name):
                self.assertIsNone(re.search(r'musehub|get_more|buildExternalLinkMenuItem|alwaysAppend', path.read_text(), re.I))
        menu = (MIXER / 'inputresourceitem.cpp').read_text()
        for item in ('buildMuseMenuItem', 'buildMsBasicMenuItem', 'buildSoundFontsMenuItem', 'buildVstMenuItem', 'midi::Program'):
            self.assertIn(item, menu)

    def test_no_online_controls(self):
        for module in ('playback', 'notation', 'notationscene', 'instrumentsscene', 'preferences'):
            files = [p for p in (SRC / module).rglob('*') if p.suffix in ('.qml', '.cpp', '.h', '.txt')]
            blocked = re.compile(r'musehub|online[ _-]?sounds|NotationRegionsBeingProcessed|download sounds', re.I)
            for path in files:
                text = path.read_text()
                # AppShell still instantiates the empty status slot.
                if path == MIXER / 'CMakeLists.txt':
                    text = text.replace('        OnlineSoundsStatusView.qml\n', '')
                self.assertIsNone(blocked.search(text), path)
        slot = (MIXER / 'OnlineSoundsStatusView.qml').read_text()
        self.assertIn('visible: false', slot)
        self.assertNotRegex(slot, r'Loader|Model|onClicked')

    def test_local_instrument_lookup(self):
        for name in ('musesamplerresolver.cpp', 'musesamplerwrapper.cpp'):
            text = (SAMPLER / name).read_text()
            self.assertNotIn('->getNextInstrument(', text)
            self.assertIn('->nextLocalInstrument(', text)
            self.assertNotIn('setupOnlineSound', text)
        handler = (SAMPLER / 'libhandler.h').read_text()
        self.assertRegex(handler, r'if \(!isOnlineInstrument\(instrument\)\)\s*\{\s*return instrument;')
        self.assertIn('ms_Instrument_is_online', handler)
        self.assertIn('getPresetList', handler)
        self.assertNotRegex(handler, r'triggerRender|clearOnlineCache|setAutoRenderInterval')
        resolver = (SAMPLER / 'musesamplerresolver.cpp').read_text()
        for token in ('loadLib(libraryPath)', 'loadApi(', 'getInstrumentInfoJson', 'getPresetList', 'MuseSamplerSoundPack'):
            self.assertIn(token, resolver)

    def test_local_audio(self):
        audio = SRC / 'framework/audio'
        for name in ('engine/internal/engineplayback.cpp', 'main/internal/audioconfiguration.cpp', 'common/rpc/rpcpacker.h'):
            self.assertNotRegex((audio / name).read_text(), r'OnlineSounds|ONLINE_SOUNDS|isOnlineAudioResource')
        self.assertIn('doSaveSoundTrack(sequenceId, destination, format)', (audio / 'engine/internal/engineplayback.cpp').read_text())
        self.assertIn('useSoundFontLowPassFilter', (audio / 'common/rpc/rpcpacker.h').read_text())
        prefs = (SRC / 'preferences/qml/MuseScore/Preferences/audiomidipreferencesmodel.h').read_text()
        self.assertIn('midiInputDevices', prefs)
        self.assertIn('midiOutputDevices', prefs)

    def test_local_fallback(self):
        bundled = SRC.parent / 'share/sound'
        for name in ('MS Basic.sf3', 'FluidR3Mono_GM.sf3'):
            self.assertTrue((bundled / name).is_file())
            self.assertIn(name, (bundled / 'CMakeLists.txt').read_text())
        source = (SRC / 'framework/audio/engine/internal/eventaudiosource.cpp').read_text()
        self.assertIn('resolveDefaultSynth(m_trackId)', source)
        instruments = (SRC / 'notation/internal/instrumentsrepository.cpp').read_text()
        self.assertIn('museSampler()->instruments()', instruments)

    def test_no_store_backend(self):
        self.assertFalse((SRC / 'musesounds/internal/musesoundsrepository.cpp').exists())
        self.assertFalse((SRC / 'musesounds/internal/musehublauncher.cpp').exists())
        self.assertFalse(list((SRC / 'musesounds').rglob('*promo*')))
        self.assertIn('add_subdirectory(stubs/musesounds)', (SRC / 'CMakeLists.txt').read_text())
        for root in ('musesounds', 'stubs/musesounds'):
            for path in (SRC / root).rglob('*'):
                if path.suffix in ('.h', '.cpp', '.qml'):
                    self.assertNotRegex(path.read_text(), r'openUrl|openApp|musehub:|musehub\.com|INetworkManager|SoundCatalogue')


if __name__ == '__main__':
    unittest.main()
