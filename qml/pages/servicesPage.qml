import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../controls"

Item {
    Rectangle {
        anchors.fill: parent
        color: Theme.background

        Rectangle {
            anchors.fill: parent
            anchors.margins: parent.width * 0.08
            radius: 6
            color: "transparent"
            border.color: Theme.accent
            border.width: 1

            Rectangle {
                color: Theme.background
                width: title.width + 16
                height: title.height
                x: 18
                y: -title.height / 2

                Text {
                    id: title
                    anchors.centerIn: parent
                    text: qsTr("Macrosoft Connect")
                    color: Theme.accentSoft
                    font.pointSize: 12
                }
            }

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 24
                spacing: 14

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("Aplikácia:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    StatusIndicator { size: 20; status: backend.app_installation_status }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("Služba:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    StatusIndicator { size: 20; status: backend.app_service_status }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 1
                    color: Theme.border
                }

                CustomButton {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 36
                    text: backend.app_installation_status === "enabled"
                          ? qsTr("Odinštalovať Macrosoft Connect")
                          : qsTr("Inštalovať Macrosoft Connect")
                    colorDefault: backend.app_installation_status === "enabled"
                                  ? Theme.danger : Theme.accentButton
                    enabled: backend.is_app_install_btn_enabled
                    onClicked: backend.install_or_uninstall()
                }

                CustomButton {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 36
                    text: qsTr("Spustiť aplikáciu")
                    enabled: backend.is_app_start_btn_enabled
                    onClicked: backend.start_app()
                }

                CustomButton {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 36
                    text: backend.app_service_status === "enabled"
                          ? qsTr("Zastaviť službu")
                          : qsTr("Spustiť službu")
                    colorDefault: backend.app_service_status === "enabled"
                                  ? Theme.danger : Theme.accentButton
                    enabled: backend.is_app_service_btn_enabled
                    onClicked: backend.toggle_service()
                }

                CustomButton {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 36
                    text: qsTr("Získať ID")
                    colorDefault: Theme.info
                    enabled: backend.is_app_rust_id_btn_enabled
                    onClicked: backend.get_rustid()
                }

                CustomButton {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 32
                    text: qsTr("Obnoviť stav")
                    colorDefault: Theme.surfaceHover
                    onClicked: backend.refresh_status()
                }

                Item { Layout.fillHeight: true }
            }
        }
    }
}
