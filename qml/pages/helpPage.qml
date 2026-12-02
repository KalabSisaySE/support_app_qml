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
            color: Theme.panelSurface

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 22
                spacing: 14

                Text {
                    text: qsTr("Ako aplikáciu používať")
                    color: Theme.textPrimary
                    font.pointSize: 15
                    font.bold: true
                }

                Text {
                    Layout.fillWidth: true
                    text: qsTr("1. Nainštalujte Macrosoft Connect tlačidom „Inštalovať Macrosoft Connect“.")
                    color: Theme.helpText
                    wrapMode: Text.Wrap
                    font.pointSize: 10
                }

                Text {
                    Layout.fillWidth: true
                    text: qsTr("2. Spustite službu, aby bola vzdialená podpora dostupná aj bez otvoreného okna.")
                    color: Theme.helpText
                    wrapMode: Text.Wrap
                    font.pointSize: 10
                }

                Text {
                    Layout.fillWidth: true
                    text: qsTr("3. Tlačidlom „Získať ID“ načítate RustDesk ID a odovzdáte ho podpore.")
                    color: Theme.helpText
                    wrapMode: Text.Wrap
                    font.pointSize: 10
                }

                Text {
                    Layout.fillWidth: true
                    text: qsTr("4. Pri probléme vytvorte diagnostický balík na karte Informácie a pošlite ho podpore.")
                    color: Theme.helpText
                    wrapMode: Text.Wrap
                    font.pointSize: 10
                }

                Text {
                    Layout.fillWidth: true
                    text: qsTr("Aplikácia pracuje iba s lokálnymi službami. Neobsahuje OBS, nahrávanie ani pripojenie na online služby.")
                    color: Theme.textDim
                    wrapMode: Text.Wrap
                    font.pointSize: 10
                    font.italic: true
                }

                Item { Layout.fillHeight: true }
            }
        }
    }
}
