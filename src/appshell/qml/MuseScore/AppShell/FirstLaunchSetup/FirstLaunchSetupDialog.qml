/*
 * SPDX-License-Identifier: GPL-3.0-only
 * MuseScore-Studio-CLA-applies
 *
 * MuseScore Studio
 * Music Composition & Notation
 *
 * Copyright (C) 2021 MuseScore Limited and others
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License version 3 as
 * published by the Free Software Foundation.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */
import QtQuick
import QtQuick.Layouts

import Muse.Ui
import Muse.UiComponents
import MuseScore.AppShell

StyledDialogView {
    id: root

    title: qsTrc("appshell/gettingstarted", "Getting started")
    contentWidth: 576
    contentHeight: 384
    margins: 20

    FirstLaunchSetupModel {
        id: setupModel
    }

    onAboutToClose: setupModel.finish()

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        spacing: 24

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ThemesPage {
                id: themes
                navigationSection: root.navigationSection
                activeButtonTitle: finishButton.text
            }
        }

        FlatButton {
            id: finishButton
            Layout.alignment: Qt.AlignRight
            text: qsTrc("appshell/gettingstarted", "Finish")
            accentButton: true

            navigation.name: "FinishButton"
            navigation.panel: NavigationPanel {
                name: "ButtonsPanel"
                section: root.navigationSection
                order: 1
                direction: NavigationPanel.Horizontal
            }
            navigation.column: 1
            navigation.onActiveChanged: {
                if (!navigation.active) {
                    accessible.ignored = false
                    themes.resetFocus()
                }
            }

            onClicked: {
                setupModel.finish()
                root.hide()
            }
        }
    }

    Timer {
        interval: 1000
        running: true
        onTriggered: {
            finishButton.navigation.accessible.ignored = true
            finishButton.navigation.requestActive()
            themes.readInfo()
        }
    }
}
