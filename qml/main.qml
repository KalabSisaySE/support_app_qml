import QtQuick
import QtQuick.Window
import QtQuick.Controls
import QtQuick.Layouts
import "controls"
import Qt.labs.settings 1.0

Window {
    id: root
    width: 900
    height: 620
    minimumWidth: 780
    minimumHeight: 540
    visible: true
    title: qsTr("Macrosoft Connect Service Manager")
    color: Theme.background

    Settings {
        id: appSettings
        category: "window"
        property int windowWidth: 900
        property int windowHeight: 620
        property string currentPage: "pages/servicesPage.qml"
        property bool showLogs: true
    }

    onWidthChanged: appSettings.windowWidth = width
    onHeightChanged: appSettings.windowHeight = height

    Component.onCompleted: {
        width = Math.max(minimumWidth, appSettings.windowWidth)
        height = Math.max(minimumHeight, appSettings.windowHeight)
        Theme.setDark(backend.is_dark_theme)
        navigate(appSettings.currentPage)
    }

    function setActive(page) {
        btnServices.isActiveMenu = page === "pages/servicesPage.qml"
        btnInfo.isActiveMenu = page === "pages/infoPage.qml"
        btnHelp.isActiveMenu = page === "pages/helpPage.qml"
    }

    function navigate(page) {
        setActive(page)
        appSettings.currentPage = page
        stackView.push(Qt.resolvedUrl(page))
    }

    QtObject {
        id: dialogs
        function showMessage(title, text, success) {
            var component = Qt.createComponent("controls/MessageDialog.qml")
            if (component.status === Component.Ready) {
                var dialog = component.createObject(root)
                if (dialog) {
                    dialog.dialogTitle = title
                    dialog.dialogText = text
                    dialog.isSuccess = success
                    dialog.open()
                }
            }
        }
    }

    Connections {
        target: backend
        function onShowDialog(title, text, success) {
            dialogs.showMessage(title, text, success)
        }
        function onThemeChanged(isDark) {
            Theme.setDark(isDark)
        }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            Layout.fillHeight: true
            Layout.preferredWidth: 220
            color: Theme.surface

            ColumnLayout {
                anchors.fill: parent
                spacing: 0

                Item {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 70
                    Text {
                        anchors.centerIn: parent
                        text: qsTr("Macrosoft")
                        color: Theme.textPrimary
                        font.pointSize: 17
                        font.bold: true
                    }
                }

                LeftMenuBtn {
                    id: btnServices
                    Layout.fillWidth: true
                    text: qsTr("Služby")
                    btnIconSource: "../../images/svg_images/services.svg"
                    isActiveMenu: true
                    onClicked: navigate("pages/servicesPage.qml")
                }
                LeftMenuBtn {
                    id: btnInfo
                    Layout.fillWidth: true
                    text: qsTr("Informácie")
                    btnIconSource: "../../images/svg_images/info.svg"
                    onClicked: navigate("pages/infoPage.qml")
                }
                LeftMenuBtn {
                    id: btnHelp
                    Layout.fillWidth: true
                    text: qsTr("Pomoc")
                    btnIconSource: "../../images/svg_images/help.svg"
                    onClicked: navigate("pages/helpPage.qml")
                }

                Item { Layout.fillHeight: true }

                CustomProgressBar {
                    Layout.fillWidth: true
                    Layout.leftMargin: 14
                    Layout.rightMargin: 14
                    Layout.preferredHeight: 8
                    visible: backend.progress > 0
                    value: backend.progress
                }

                CustomButton {
                    Layout.fillWidth: true
                    Layout.margins: 14
                    Layout.preferredHeight: 32
                    text: appSettings.showLogs ? qsTr("Skryť protokol") : qsTr("Zobraziť protokol")
                    onClicked: appSettings.showLogs = !appSettings.showLogs
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            StackView {
                id: stackView
                Layout.fillWidth: true
                Layout.fillHeight: true
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: appSettings.showLogs ? 150 : 0
                visible: appSettings.showLogs
                color: Theme.logBackground

                ScrollView {
                    anchors.fill: parent
                    anchors.margins: 8
                    clip: true

                    TextArea {
                        id: logArea
                        readOnly: true
                        wrapMode: Text.Wrap
                        font.family: "Monospace"
                        font.pointSize: 9
                        color: Theme.logText
                        background: Rectangle { color: "transparent" }

                        Connections {
                            target: backend
                            function onNewLogAdded(message) {
                                logArea.append(message)
                            }
                        }
                    }
                }
            }
        }
    }
}
