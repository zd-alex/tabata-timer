import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSlot, pyqtSignal
from PyQt6.QtCore import QTimer

import threading
import time
import configparser
import winsound
import datetime

config = configparser.ConfigParser(default_section=None)
config.optionxform = str  # Сохраняем оригинальный регистр ключей


class TabataTimer(QObject):
    displayTextChanged = pyqtSignal(str)
    timeChanged = pyqtSignal()
    isRunningChanged = pyqtSignal()
    isDoneChanged = pyqtSignal(bool)
    exercisesChanged = pyqtSignal()
    restTimeChanged = pyqtSignal()
    notificationTimeChanged = pyqtSignal()
    repeatesChanged = pyqtSignal()

    def __init__(self, repeates: int = 5, rest_time=5, notification_time=3):
        super().__init__()
        self._exercises = {
            # '1': "Приседания",
            # '2': "Отжимания"
        }
        self._current_exercise = None

        self._repeates = repeates
        self._rest_time = rest_time
        self._notification_time = notification_time

        self._current_approach = 0
        self.prepare_time = 10
  
        self._time_left = self.prepare_time
        self._time_training = 0
        self._time = 0

        self._is_running = False
        self._done = None
        self.training = False
        self.resting = False
        self.completed = False
        self.timer = QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._update_time)
        self._amount = 0

        # Подключаем сигнал к методу
        self.isDoneChanged.connect(self.on_isDoneChanged)
        self.exercisesChanged.connect(self.on_exercisesChanged)
        self._text = 'Приветствую!'

    @pyqtProperty(int, notify=exercisesChanged)
    def current_exercise(self):
        return self._current_exercise

    @current_exercise.setter
    def current_exercise(self, value):
        if self._current_exercise != value:
            self._current_exercise = value
            self.exercisesChanged.emit()

    def on_exercisesChanged(self):
        if self.current_exercise is not None:
            type_exercise = self._exercises.get(self.current_exercise, None)
            if type_exercise is not None:
                self.repeates = int(config.get(
                    type_exercise, 'Количество подходов', fallback=5))
                self.rest_time = int(config.get(
                    type_exercise, 'Время отдыха (сек)', fallback=100))
                self.notification_time = int(config.get(
                    type_exercise, 'Уведомлять за (сек)', fallback=10))

    @pyqtProperty('QVariantList', notify=exercisesChanged)
    def exercise_list(self):
        return [{"code": k, "name": v} for k, v in self._exercises.items()]


    @pyqtSlot(str, int)
    def add_exercise(self, value, index):
        print('add', value, index)
        self._exercises[index] = value
        self.exercisesChanged.emit()

    @pyqtProperty(str, notify=displayTextChanged)
    def displayText(self):
        return self._text

    @displayText.setter
    def displayText(self, value):
        if self._text != value:
            self._text = value
            self.displayTextChanged.emit(value)

    @pyqtProperty(bool, notify=isDoneChanged)
    def done(self):
        return self._done

    def on_isDoneChanged(self, is_done):
        """выполняется при изменении сигнала isDoneChanged"""
        # if is_done == None:
        #     return
        if is_done:
            self._current_approach += 1
            if self._current_approach == self.repeates:
                self.displayText = 'Тренировка\nзавершена'
                self.writeLog('Тренировка завершена \n')
                # self.completed = True
                self._is_running = False
                self.timer.stop()
                self.isRunningChanged.emit()
            else:
                # self.displayText = 'Отдых...'
                self._time_training = 0
                self._time_left = self.rest_time  # self._rest_time
                self.training = False
                self.resting = True
                print('добавить запись в таблицу')

    @done.setter
    def done(self, value):
        # print(value)
        if self._done != value:
            self._done = value
            self.isDoneChanged.emit(value)

    @pyqtProperty(int, notify=timeChanged)
    def time_training(self):
        return self._time_training

    @pyqtProperty(bool, notify=isRunningChanged)
    def isRunning(self):
        return self._is_running

    def _update_time(self):
        if self._time_left > 0:
            if self.resting:
                self.displayText = 'Отдых'
            self._time_left -= 1
            self.done = False
        else:
            self.training = True

        if self.training:
            self.displayText = 'Работа!'
            self._time_training += 1

        self.timeChanged.emit()

        if 1 < self._time_left <= self._notification_time:
            winsound.Beep(1000, 200)
        if self._time_left == 1:
            winsound.Beep(1000, 700)

    @pyqtProperty(str, notify=timeChanged)
    def formattedTime(self):
        mytime = self._time_training if self.training else self._time_left
        minutes = mytime // 60
        seconds = mytime % 60
        return f"{minutes:02d}:{seconds:02d}"

    @pyqtSlot()
    def start(self):
        self._time_left = self.prepare_time
        self._time_training = 0
        self._current_approach = 0
        self._amount = 0
        if not self._is_running:
            self.displayText = 'Подготовка'
            self._is_running = True
            self.timer.start()
            self.writeLog(self._exercises.get(self.current_exercise, None))
        else:
            self._is_running = False
            self.timer.stop()
            self.displayText = 'Приветствую'
        self.resting = False
        self.training = False



        self.timeChanged.emit()
        self.isRunningChanged.emit()

    @pyqtSlot()
    def save_settings(self):
        # Добавление секций и опций
        section = self._exercises[self._current_exercise]
        config[section] = {
            'Количество подходов': str(self.repeates),
            'Время отдыха (сек)': str(self.rest_time),
            'Уведомлять за (сек)': str(self.notification_time)
        }
        # Запись в файл
        # with open('config.ini', 'w', encoding='utf-8-sig') as configfile:
        with open('config.ini', 'w') as configfile:
            config.write(configfile)
        print(f'Выполнено')

    @pyqtSlot(int)
    def exercise_type(self, value):
        self._current_exercise = value
        print(f'Тип упражений: {self._current_exercise}')

    # @pyqtSlot(int)
    # def repeate_times(self, value):
    #     self._repeates = value
    #     print(f'Кол-во подходов: {self._repeates}')

    @pyqtSlot(int)
    def notification_time(self, value):
        self._notification_time = value
        print(f'Время уведомления: {self._notification_time}')

    @pyqtSlot(int)
    def setRestTime(self, value):
        self.rest_time = value
        # print(f'Время отдыха: {self._rest_time}')

    @pyqtProperty(int, notify=restTimeChanged)
    def rest_time(self):
        return self._rest_time

    @rest_time.setter
    def rest_time(self, value):
        if self._rest_time != value:
            self._rest_time = value
            self.restTimeChanged.emit()

    @pyqtSlot(int)
    def setNotificationTime(self, value):
        self.notification_time = value

    @pyqtProperty(int, notify=notificationTimeChanged)
    def notification_time(self):
        return self._notification_time

    @notification_time.setter
    def notification_time(self, value):
        if self._notification_time != value:
            self._notification_time = value
            self.notificationTimeChanged.emit()

    @pyqtSlot(int)
    def setRepeates(self, value):
        self.repeates = value

    @pyqtSlot(str, int, int)
    def writeLog(self, name, count=0, time=0):
        current_datetime = datetime.datetime.now()
        print(f'{name}, {count}, {time}')
        self._amount += count
        try:
            with open('log.txt', mode='+a', encoding='utf-8') as f:
                if self._current_approach == self.repeates:
                    f.write(f'\nТренировка завершена: {self._amount} повторений\n\n')
                elif count == 0:
                    f.write(f'{current_datetime.strftime('%Y-%m-%d %H:%M:%S')} \t {name} (отдых {self.rest_time} сек)\n')
                else:
                    f.write(f'повторений: {count}; время выполнения: {time} сек\n')
        except Exception as e: 
            print(e)

    @pyqtProperty(int, notify=repeatesChanged)
    def repeates(self):
        return self._repeates

    @repeates.setter
    def repeates(self, value):
        if self._repeates != value:
            self._repeates = value
            self.repeatesChanged.emit()



if __name__ == '__main__':
    app = QApplication(sys.argv)
    try:
        with open('config.ini', 'r') as configfile:
            config.read_file(configfile)
            # section_name = 'Settings'
    except Exception as e:
        print(e)



    try:
        par1 = int(config.get('Приседания', 'Количество подходов', fallback=5))
        par2 = int(config.get('Приседания', 'Время отдыха (сек)', fallback=100))
        par3 = int(config.get('Приседания', 'Уведомлять за (сек)', fallback=10))
    except configparser.NoSectionError:
        print("Секция не найдена")
    except configparser.NoOptionError:
        print("Опция не найдена")

    tabata = TabataTimer(repeates=par1, rest_time=par2, notification_time=par3)
    
    
    for i, section in enumerate(config, 0):
        if section is None: continue
        print(f"\n[{section}]")
        tabata.add_exercise(section, i)
        for key in config[section]:
            print(f"{key}: {config[section][key]}")

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty('tabata', tabata)
    engine.load('main.qml')

    sys.exit(app.exec())
