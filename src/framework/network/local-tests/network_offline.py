"""Run with python3. No Qt, DNS, sockets, or external services required."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
NETWORK = ROOT / 'network/internal'
LANGUAGES = ROOT / 'languages/internal'


class Offline(unittest.TestCase):
    def test_hosts(self):
        with tempfile.TemporaryDirectory(dir=NETWORK) as tmp:
            binary = Path(tmp) / 'hosts'
            subprocess.run(['g++', '-std=c++17', '-x', 'c++', '-', '-I', NETWORK, '-o', binary],
                           env=dict(os.environ, TMPDIR=tmp), check=True, text=True, input=r'''
#include "loopback.h"
#include <cassert>
int main() {
    using muse::network::isLoopbackLiteral;
    for (auto host : {"127.0.0.1", "127.255.1.2", "::1", "0:0:0:0:0:0:0:1"})
        assert(isLoopbackLiteral(host));
    for (auto host : {"", "localhost.example", "127.example", "127.0.0.1.example", "::",
                      "0.0.0.0", "128.0.0.1", "10.0.0.1", "192.168.1.1", "2001:db8::1"})
        assert(!isLoopbackLiteral(host));
}
''')
            subprocess.run([binary], check=True)

    def test_dispatch(self):
        source = (NETWORK / 'networkmanager.cpp').read_text()
        body = source.split('NetworkManager::execRequest(', 1)[1]
        guard = body.index('!isLocalRequest(')
        self.assertIn('Err::NetworkError', body[guard:body.index('openDevice(')])
        for token in ('url.isValid()', 'url.isLocalFile()', 'url.authority().isEmpty()',
                      'isLoopbackLiteral(', 'QNetworkProxy::NoProxy', 'QNetworkRequest::ManualRedirectPolicy',
                      'setHost("127.0.0.1")'):
            self.assertIn(token, source)

    def test_language_update(self):
        source = (LANGUAGES / 'languagesservice.cpp').read_text()
        offline = source.split('LanguagesService::update(', 1)[1].split('#else', 1)[0]
        self.assertNotIn('networkManagerCreator', offline)
        self.assertIn('QTimer::singleShot', offline)
        self.assertIn('progress.finish(', offline)
        config = (LANGUAGES / 'languagesconfiguration.cpp').read_text()
        for name in ('languagesUpdateUrl', 'languageFileServerUrl'):
            self.assertIn('return {};', config.split('::' + name, 1)[1].split('#else', 1)[0])


if __name__ == '__main__':
    unittest.main()
