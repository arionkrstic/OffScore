import QtQuick
import Muse.Dock 1.0 as Dock
import Muse.UiComponents

Dock.DockPanelView {
    id: dockPanel

    required property var page
    required property var controller

    visible: false
    location: Dock.Location.Left
    width: page.verticalPanelDefaultWidth
    minimumWidth: page.verticalPanelDefaultWidth
    maximumWidth: page.verticalPanelDefaultWidth
    minimumHeight: page.panelMinDimension
    maximumHeight: page.panelMaxDimension
    groupName: page.verticalPanelsGroup
    dropDestinations: page.verticalPanelDropDestinations
    navigationSection: page.navigationPanelSec(location)

    Item {
        anchors.fill: parent

        Column {
            anchors.fill: parent
            anchors.margins: 16
            spacing: 12

            StyledTextLabel {
                width: parent.width
                horizontalAlignment: Text.AlignLeft
                wrapMode: Text.WordWrap
                text: dockPanel.controller ? dockPanel.controller.connectionStatusText() : "Bridge unavailable"
            }

            Row {
                spacing: 8
                FlatButton {
                    width: 100
                    text: "Start Bridge"
                    enabled: !!dockPanel.controller && !dockPanel.controller.bridgeRunning
                    onClicked: dockPanel.controller.startBridge("dock start button")
                }
                FlatButton {
                    width: 72
                    text: "Reconnect"
                    enabled: !!dockPanel.controller && dockPanel.controller.bridgeRunning
                    onClicked: dockPanel.controller.restartBridge()
                }
                FlatButton {
                    width: 72
                    text: "Stop"
                    enabled: !!dockPanel.controller && dockPanel.controller.bridgeRunning
                    onClicked: dockPanel.controller.shutdown()
                }
            }

            StyledTextLabel {
                width: parent.width
                horizontalAlignment: Text.AlignLeft
                opacity: 0.75
                text: "127.0.0.1:8766" + (dockPanel.controller && dockPanel.controller.connectionAttempts
                      ? "    ·    Attempt " + dockPanel.controller.connectionAttempts + "" : "")
            }

            StyledTextLabel {
                width: parent.width
                horizontalAlignment: Text.AlignLeft
                wrapMode: Text.WordWrap
                text: dockPanel.controller && dockPanel.controller.bridgeRunning
                      ? "The bridge stays active when this panel closes. Click Stop to disconnect."
                      : "Click Start Bridge to connect this window."
            }
        }
    }
}