import QtQuick 2.13
import QtQuick.Window 2.13
import QtQuick.Controls 2.13
import QtQuick.Layouts 1.12
//import QtQuick.Controls.Basic
//import QtQuick.Controls.Material 2.15
import QtQuick.Controls.Universal 2.15


import "./components"

ApplicationWindow {
    width: 640
    height: 480
    visible: true
    title: `Tabata-timer v.0.2 (${exercise_type.currentText})`
    minimumWidth: 640
    minimumHeight: 480

    Timer {
        interval: 1000
        running: true
        repeat: true
        onTriggered: timeText.text = Qt.formatDateTime(new Date(), "dd.MM.yyyy hh:mm:ss")
    }
    footer: Rectangle {
        height: 25
        width: parent.width
        border.color: 'grey'
        color: 'gainsboro'
        border.width: 1
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 5
            anchors.rightMargin: 5
            Item {
                Layout.fillHeight: true
                Layout.fillWidth: true
            }
            Rectangle {
                width: 1
                height: parent.height
                color: 'grey'
            }
            Text {
                id: timeText
                verticalAlignment: Qt.AlignVCenter
                font.pixelSize: 14
                text: Qt.formatDateTime(new Date(), "dd.MM.yyyy hh:mm:ss")
            }
        }
    }
    TabBar {
        id: bar
        width: parent.width
        background: Rectangle {
            color: "#eeeeee"
        }
        // implicitHeight: 60
        TabButton {
            id: control
            implicitHeight: 40
            text: qsTr("Тренировка")
//            contentItem: Text {
//                   text: control.text
//                   font: control.font
//                   opacity: enabled ? 1.0 : 0.3
////                   color: control.down ? "#17a81a" : "#21be2b"
//                   horizontalAlignment: Text.AlignHCenter
//                   verticalAlignment: Text.AlignVCenter
//                   elide: Text.ElideRight
//               }

//               background: Rectangle {
//                   implicitWidth: 100
//                   implicitHeight: 40
//                   opacity: enabled ? 1 : 0.3
//                   color: control.down ? "#17a81a" : "#21be2b"
//                   border.width: 1
//                   radius: 2
//               }
        }
        TabButton {
            id: control2
            implicitHeight: 40
            text: qsTr("Настройки")

//             contentItem: Text {
//                 text: parent.text
//                 font: parent.font
////                 color: parent.enabled ? "black" : "gray" // Настройте цвет по желанию
//                 horizontalAlignment: Text.AlignHCenter // Выравнивание по горизонтали
//                 verticalAlignment: Text.AlignVCenter   // Выравнивание по вертикали
//             }
//             background: Rectangle {
//                 implicitWidth: 100
//                 implicitHeight: 40
//                 opacity: enabled ? 1 : 0.3
//                 color: control2.down ? "black" : "gray"
//                 border.width: 1
//                 radius: 2
//             }
//             contentItem: Text {
//                 // text: parent.text
//                 // font: parent.font
//                 text: qsTr("Настройки")
//                 color: parent.enabled ? "black" : "gray"
//                 anchors.centerIn: parent
//             }
        }
    }
    Dialog {
        id: dialog
        anchors.centerIn: Overlay.overlay
        title: "Подтверждение"
        modal: true
        standardButtons: Dialog.Yes | Dialog.No
        Label {
            text: "Вы уверены, что хотите продолжить?"
            anchors.fill: parent
        }
        onAccepted: {
            trainingModel.clear();
            tabata.start();
            tabata.done = false;
        }
        onRejected: console.log("Нет")
    }
    StackLayout {
        anchors.fill: parent
        anchors.topMargin: bar.height
        //        width: parent.width
        currentIndex: bar.currentIndex
        Item {
            id: homeTab
            RowLayout {
                anchors.fill: parent
                anchors.margins: 10
                Rectangle {
                    Layout.fillHeight: true
                    Layout.fillWidth: true
                    Layout.preferredWidth: 400
                    color: 'transparent'
                    border.color: 'grey'
                        ListView {
                            id: view
                            anchors.fill: parent
                            anchors.topMargin: 0
                            model: trainingModel
                            section {
                                property: "category"
                                criteria: ViewSection.FullString
                                delegate: Rectangle {
                                    width: parent.width
                                    height: 26
                                    color: "lightsteelblue"
                                    Text {
                                        anchors.centerIn: parent
                                        font.pixelSize: 16
                                        text: section
                                        font.bold: true
                                    }
                                }
                            }
                            delegate: trainingDelegate
                            // Настройки прокрутки
                            clip: true                     // Обрезать содержимое за границами
                            boundsBehavior: Flickable.StopAtBounds  // Запретить перетягивание дальше границ
                            ScrollBar.vertical: ScrollBar {
                                // Добавить вертикальную полосу прокрутки
                                policy: ScrollBar.AsNeeded   // Показывать только при необходимости
                            }
                        }
                    
                }
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredWidth: 150
                    Layout.fillHeight: true
                    border.color: 'grey'
                    color: 'transparent'

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 5
                        Label {
                            text: tabata ? tabata.displayText : ''
                            font.pixelSize: 20
                            Layout.alignment: Qt.AlignHCenter
                        }
                        Label {
                            id: timeLabel
                            text: tabata ? tabata.formattedTime : ''
                            font.pixelSize: 48
                            Layout.alignment: Qt.AlignHCenter
                        }
                        Button {
                            id: startButton
                            Layout.preferredWidth: 120
                            Layout.preferredHeight: 60
                            Layout.alignment: Qt.AlignHCenter
                            text: tabata? tabata.isRunning ? "Сбросить" : "Начать": ""

                            onClicked: {
                                if (tabata.isRunning) {
                                    dialog.open();
                                } else {
                                    trainingModel.clear();
                                    tabata.start();
                                    tabata.done = false;
                                }
                            }
//                            background: Rectangle {
//                                implicitWidth: 100
//                                implicitHeight: 40
//                                opacity: enabled ? 1 : 0.3
//                                border.color: startButton.down ? "#17a81a" : "#21be2b"
//                                border.width: 1
//                                radius: 2
//                            }
                            // background: Rectangle {
                            //     color: "#4CAF50"
                            //     radius: 5
                            // }
                            // contentItem: Text {
                            //     font.pixelSize: 20
                            //     text: startButton.text
                            //     color: "white"
                            //     horizontalAlignment: Text.AlignHCenter
                            //     verticalAlignment: Text.AlignVCenter
                            // }
                        }
                        Item {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 40
                        }
                        Label {
                            text: qsTr("Повторений")
                            Layout.alignment: Qt.AlignHCenter
                        }
                        SpinBox {
                            id: repeate_times_in_once
                            Layout.preferredHeight: 30
                            Layout.preferredWidth: 100
                            Layout.alignment: Qt.AlignHCenter
                            editable: true
                            value: tabata ? tabata.repetitions_num : 1
                            to: 1000
                            onValueChanged: {
                                // tabata.setRepetitions_num(value);
                                tabata.repetitions_num = value
                            }
                        
                            // onValueChanged: {
                            //     tabata.repeate_times_in_once(value)
                            // }
                            // Binding {
                            //     target: repeate_times_in_once
                            //     property: "value"
                            //     value: tabata ? tabata.repetitions_num : 1
                            //     when: tabata !== null && tabata !== undefined
                            // }
                                // Component.onCompleted: {
                                // if (tabata) {
                                //     value = tabata.repetitions_num
                                // }
                            // }
                        }
                        Button {
                            id: continueButton
                            Layout.preferredWidth: 120
                            Layout.preferredHeight: 60
                            Layout.alignment: Qt.AlignHCenter
                            text: "Выполнено"
                            enabled: tabata ? tabata.isRunning: false
                            opacity: enabled ? 1 : 0.6
                            onClicked: {
                                trainingModel.append({
                                    category: exercise_type.currentText,
                                    count: repeate_times_in_once.value,
                                    training_time: tabata.time_training
                                });
                                tabata.writeLog(exercise_type.currentText, repeate_times_in_once.value, tabata.time_training)
                                tabata.done = true;
                            }
                            // background: Rectangle {
                            //     color: "#4CAF50"
                            //     radius: 5
                            // }
                            // contentItem: Text {
                            //     font.pixelSize: 20
                            //     text: continueButton.text
                            //     color: "white"
                            //     horizontalAlignment: Text.AlignHCenter
                            //     verticalAlignment: Text.AlignVCenter
                            // }
                        }
                    }
                }
            }
        }
        Item {
            id: settingsTab
            GridLayout {
                anchors.fill: parent
                anchors.margins: 10
                flow: GridLayout.TopToBottom
                rows: 11
                Item {
                    Layout.rowSpan: 10
                    Layout.fillWidth: true
                }
                Button {
                    text: 'Открыть лог'
                    implicitWidth: 150
                    onClicked: {
                        tabata.open_history();
                    }
                }


                Column {
                    Layout.rowSpan: 2
                    spacing: 5
                    Label {
                        text: qsTr("Тип тренировки")
                    }
                    ComboBox {
                        id: exercise_type
                        height: 35
                        implicitWidth: 150
                        padding: 5
                        // model: ['Приседания', "Отжимания"]
                        model: tabata ? tabata.exercise_list: []
                        // textRole: "name"
                        // valueRole: "code"
                        editable: false
                        onCurrentIndexChanged: {
                            Qt.callLater(function() {
                                // console.log("Selected (delayed):", currentValue);
                                tabata.current_exercise = currentText
                            });
                        }
                        onAccepted: {
                            // Если текст не найден в модели, добавляем новый элемент
                            if (find(editText) === -1) {
                                tabata.add_exercise(editText, count + 1);
                            }
                        }
                    }
                    // TextField {
                    //     id: newItemField
                    //     placeholderText: "Введите новый тип"
                    //     width: 150
                    // }
                }

                Column {
                    Layout.rowSpan: 2
                    spacing: 5
                    Label {
                        text: qsTr("Количество подходов")
                    }
                    SpinBox {
                        height: 30
                        implicitWidth: 150
                        editable: true
                        value: tabata ? tabata.repeates : 1
                        onValueChanged: {
                            tabata.setRepeates(value);
                        }
                    }
                }
                Column {
                    Layout.rowSpan: 2
                    spacing: 5
                    Label {
                        text: qsTr("Количество повторений")
                    }
                    SpinBox {
                        height: 30
                        implicitWidth: 150
                        editable: true
                        value: tabata ? tabata.repetitions_num : 1
                        to: 1000
                        onValueChanged: {
                            tabata.repetitions_num = value
                        }
                    }
                }
                Column {
                    Layout.rowSpan: 2
                    spacing: 5
                    Label {
                        text: qsTr("Время отдыха, сек")
                    }
                    SpinBox {
                        editable: true
                        height: 30
                        implicitWidth: 150
                        value: tabata ? tabata.rest_time: 10
                        onValueChanged: {
                            tabata.setRestTime(value);
                        }
                    }
                }
                Column {
                    Layout.rowSpan: 2
                    spacing: 5
                    Label {
                        text: qsTr("Оповещать за..., сек")
                    }
                    SpinBox {
                        height: 30
                        implicitWidth: 150
                        editable: true
                        value: tabata ? tabata.notification_time: 5
                        onValueChanged: {
                            tabata.setNotificationTime(value);
                        }
                    }
                }
                Button {
                    text: 'Сохранить'
                    implicitWidth: 150
                    onClicked: {
                        tabata.save_settings();
                    }
                }
            }
        }
    }
    ListModel {
        id: trainingModel
    }

    Component {
        id: trainingDelegate
        Item {
            height: 30
            readonly property int defaultFontSize: 18
            RowLayout {
                width: parent.width
                //                width: listView.width
                // width: ListView.view.width
                Text {
                    leftPadding: 5
                    text: (index + 1) + "."
                    width: 30
                    horizontalAlignment: Text.AlignRight
                    font.pixelSize: defaultFontSize
                }
                // Text {
                //     text: name
                //     font.pixelSize: defaultFontSize
                // }
                Text {
                    text: `Повторений: <b>${count}</b>`
                    font.pixelSize: defaultFontSize
                }
                Text {
                    text: `Время выполнения: <b>${training_time}</b>`
                    font.pixelSize: defaultFontSize
                }
            }
        }
    }
}
