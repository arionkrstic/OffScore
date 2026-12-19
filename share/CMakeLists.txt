# SPDX-License-Identifier: GPL-3.0-only
# MuseScore-Studio-CLA-applies
#
# MuseScore Studio
# Music Composition & Notation
#
# Copyright (C) 2021 MuseScore Limited and others
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 3 as
# published by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

subdirs(autobotscripts icons templates wallpapers locale styles sound manual instruments)

install (DIRECTORY
    plugins
    DESTINATION ${Mscore_SHARE_NAME}${Mscore_INSTALL_NAME}
    PATTERN ".*" EXCLUDE
    )

if (OS_IS_LIN)
    set(MCP_SOURCE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../local-mcp")
    install(FILES "${CMAKE_CURRENT_SOURCE_DIR}/../src/appshell/qml/MuseScore/AppShell/resources/mu_logo.svg"
        DESTINATION share RENAME KrsticScore.svg)
    set(MCP_PLUGIN_DIR "${Mscore_SHARE_NAME}${Mscore_INSTALL_NAME}plugins")

    install(FILES "${MCP_SOURCE_DIR}/autostart/main.js" "${MCP_SOURCE_DIR}/autostart/manifest.json"
        DESTINATION "${Mscore_SHARE_NAME}${Mscore_INSTALL_NAME}extensions/mcp-autostart")
    # The legacy action URI depends on the installed path and filename.
    install(FILES "${MCP_SOURCE_DIR}/musescore-mcp-websocket.qml"
        DESTINATION "${MCP_PLUGIN_DIR}"
        RENAME musescore-mcp-multi.qml
    )
    install(FILES
        "${MCP_SOURCE_DIR}/mcp-dock-panel.qml"
        "${MCP_SOURCE_DIR}/MuseScoreBridgeState.js"
        DESTINATION "${MCP_PLUGIN_DIR}"
    )
    install(FILES "${MCP_SOURCE_DIR}/LICENSE"
        DESTINATION "${MCP_PLUGIN_DIR}"
        RENAME musescore-mcp-LICENSE
    )
endif()

install (DIRECTORY
    extensions
    DESTINATION ${Mscore_SHARE_NAME}${Mscore_INSTALL_NAME}
    PATTERN ".*" EXCLUDE
    )

install (DIRECTORY
    workspaces
    DESTINATION ${Mscore_SHARE_NAME}${Mscore_INSTALL_NAME}
    PATTERN ".*" EXCLUDE
    )
