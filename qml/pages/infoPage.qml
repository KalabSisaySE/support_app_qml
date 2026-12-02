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
                    text: qsTr("Informácie")
                    color: Theme.accentSoft
                    font.pointSize: 12
                }
            }

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 24
                spacing: 12

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("Verzia:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: backend.app_version; color: Theme.valueText; font.pixelSize: 15; font.bold: true }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("Režim:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text {
                        text: backend.is_user_lectoure ? qsTr("Lektor") : qsTr("Klient")
                        color: Theme.valueText
                        font.pixelSize: 15
                        font.bold: true
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("Prístupový kód:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: backend.access_code; color: Theme.valueText; font.pixelSize: 15; font.bold: true }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("RustDesk ID:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: backend.rust_id; color: Theme.valueText; font.pixelSize: 15; font.bold: true }
                    CustomButton {
                        text: qsTr("Kopírovať ID")
                        Layout.preferredWidth: 110
                        Layout.preferredHeight: 28
                        onClicked: backend.copy_rust_id()
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 1
                    color: Theme.border
                }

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

                Item { Layout.fillHeight: true }

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("Podpora:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    CustomButton {
                        text: qsTr("Diagnostický balík")
                        Layout.preferredWidth: 190
                        Layout.preferredHeight: 28
                        onClicked: backend.create_diagnostics_bundle()
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Label { text: qsTr("Vzhľad:"); color: Theme.textPrimary; font.pointSize: 11 }
                    Item { Layout.fillWidth: true }
                    CustomButton {
                        text: qsTr("Prepnúť tému")
                        Layout.preferredWidth: 190
                        Layout.preferredHeight: 28
                        onClicked: backend.toggle_theme()
                    }
                }
            }
        }
    }
}
