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

pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts

import Muse.Ui
import Muse.UiComponents
import Muse.Dock

import MuseScore.Playback
import MuseScore.Project

DockPage {
    id: root

    property string section: "scores"

    property var window: null

    objectName: "Home"
    uri: "musescore://home"

    onSetParamsRequested: function(params) {
        if (params["section"]) {
            setCurrentCentral(params["section"])
        }
    }

    function setCurrentCentral(name) {
        switch (name) {
        case "plugins": // legacy link
        case "extensions":
            root.section = "extensions"
            root.central = extensionsComp
            break
        case "musesounds":
            root.section = name
            root.central = museSoundsComp
            break
        default:
            root.section = "scores"
            root.central = scoresComp
        }
    }

    panels: [
        DockPanel {
            id: menuPanel

            objectName: "homeMenu"

            readonly property int maxFixedWidth: 260
            readonly property int minFixedWidth: 76
            readonly property bool iconsOnly: root.window
                                                ? root.window.width < (root.window.minimumWidth + maxFixedWidth - minFixedWidth)
                                                : false
            readonly property int currentFixedWidth: iconsOnly ? minFixedWidth : maxFixedWidth

            width: currentFixedWidth
            minimumWidth: currentFixedWidth
            maximumWidth: currentFixedWidth

            floatable: false
            closable: false

            HomeMenu {
                currentPageName: root.section
                iconsOnly: menuPanel.iconsOnly

                onSelected: function(name) {
                    root.setCurrentCentral(name)
                }
            }
        }
    ]

    central: scoresComp

    Component {
        id: scoresComp

        Rectangle {
            property alias navigationSection: scoresNav

            color: ui.theme.backgroundSecondaryColor

            ScoresPageModel { id: actions }

            RecentScoresModel {
                id: recents
                Component.onCompleted: recents.loadLocal()
            }

            NavigationSection {
                id: scoresNav
                name: "RecentScores"
                order: 3
            }

            NavigationPanel {
                id: controlsNav
                name: "HomeScoresControls"
                section: scoresNav
                direction: NavigationPanel.Horizontal
                order: 1
                accessible.name: qsTrc("project", "Scores actions")
            }

            RowLayout {
                id: controls
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.margins: 46
                spacing: 12

                StyledTextLabel {
                    Layout.fillWidth: true
                    text: qsTrc("project", "Scores")
                    font: ui.theme.titleBoldFont
                    horizontalAlignment: Text.AlignLeft
                }

                SearchField {
                    id: searchField
                    Layout.preferredWidth: 220
                    navigation.name: "Scores Search"
                    navigation.panel: controlsNav
                    navigation.order: 1
                    accessible.name: qsTrc("project", "Search recent scores")
                }

                FlatButton {
                    readonly property bool grid: actions.viewType === ScoresPageModel.Grid
                    icon: grid ? IconCode.LIST : IconCode.GRID
                    navigation.name: "SwitchView"
                    navigation.panel: controlsNav
                    navigation.order: 2
                    toolTipTitle: grid ? qsTrc("project", "List view") : qsTrc("project", "Grid view")
                    onClicked: actions.viewType = grid ? ScoresPageModel.List : ScoresPageModel.Grid
                }

                FlatButton {
                    text: qsTrc("project", "New")
                    accentButton: true
                    navigation.name: "NewScore"
                    navigation.panel: controlsNav
                    navigation.order: 3
                    onClicked: actions.createNewScore()
                }

                FlatButton {
                    text: qsTrc("project", "Open other…")
                    navigation.name: "Open other Score"
                    navigation.panel: controlsNav
                    navigation.order: 4
                    onClicked: actions.openOther()
                }
            }

            Loader {
                id: recentView
                anchors.top: controls.bottom
                anchors.topMargin: 24
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                sourceComponent: actions.viewType === ScoresPageModel.List ? listComp : gridComp
            }

            Component {
                id: gridComp
                ScoresGridView {
                    model: recents
                    searchText: searchField.searchText
                    allowRemoveFromRecentFiles: true
                    isNoResultsMessageAllowed: false
                    navigation.section: scoresNav
                    navigation.order: 2
                }
            }

            Component {
                id: listComp
                ScoresListView {
                    model: recents
                    searchText: searchField.searchText
                    allowRemoveFromRecentFiles: true
                    showNewScoreItem: true
                    navigation.section: scoresNav
                    navigation.order: 2
                }
            }

            Connections {
                target: recentView.item
                function onCreateNewScoreRequested() {
                    actions.createNewScore()
                }
                function onOpenScoreRequested(scorePath, displayName) {
                    Qt.callLater(actions.openScore, scorePath, displayName)
                }
                function onRevealInFileBrowserRequested(scorePath) {
                    Qt.callLater(actions.revealInFileBrowser, scorePath)
                }
                function onRemoveFromRecentFilesRequested(scorePath) {
                    recents.removeRecentScore(scorePath)
                }
            }
        }
    }

    Component {
        id: extensionsComp

        PluginsPage {}
    }

    Component {
        id: museSoundsComp

        Rectangle {
            property alias navigationSection: soundsNav

            color: ui.theme.backgroundSecondaryColor

            SoundProfilesModel {
                id: profiles
                Component.onCompleted: profiles.init()
            }

            NavigationSection {
                id: soundsNav
                name: "Sounds"
                order: 3
            }

            NavigationPanel {
                id: profileNav
                section: soundsNav
                name: "SoundProfiles"
                order: 1
                direction: NavigationPanel.Vertical
                accessible.name: qsTrc("appshell", "Sounds")
            }

            Column {
                anchors.fill: parent
                anchors.margins: 46
                spacing: 16

                StyledTextLabel {
                    text: qsTrc("appshell", "Sounds")
                    font: ui.theme.titleBoldFont
                }

                StyledTextLabel {
                    text: qsTrc("appshell", "Default sound profile for new scores")
                }

                StyledTextLabel {
                    visible: availableProfiles.rowCount === 0
                    text: qsTrc("appshell", "No local sound profiles available.")
                }

                Repeater {
                    model: SortFilterProxyModel {
                        id: availableProfiles
                        sourceModel: profiles
                        filters: FilterValue {
                            roleName: "isEnabled"
                            roleValue: true
                            compareType: CompareType.Equal
                        }
                    }

                    delegate: FlatButton {
                        required property int index
                        required property string title

                        text: title
                        accentButton: profiles.defaultProjectsProfile === title
                        navigation.name: title
                        navigation.panel: profileNav
                        navigation.order: index + 1
                        onClicked: profiles.defaultProjectsProfile = title
                    }
                }
            }
        }
    }
}
