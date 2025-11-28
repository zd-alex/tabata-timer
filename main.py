import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSlot, pyqtSignal
from PyQt6.QtCore import QTimer

import config
import winsound
import datetime


class TabataTimer(QObject):
    displayTextChanged = pyqtSignal(str)
    timeChanged = pyqtSignal()
    isRunningChanged = pyqtSignal()
    isDoneChanged = pyqtSignal(bool)
    exercisesChanged = pyqtSignal()
    restTimeChanged = pyqtSignal()
    notificationTimeChanged = pyqtSignal()
    repeatesChanged = pyqtSignal()
    repetitionsChanged = pyqtSignal(int)

    def __init__(self, settings):
        super().__init__()
        self._exercises = set()

        self.settings = settings
        self._config = self.settings.config
        self.log = None
        self.load_settings()

        self._current_exercise = None
        self._repeates = 0
        self._rest_time = 0
        self._notification_time = 0
        self._repetitions_num = 0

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

    def load_settings(self):
        """Инициализация данными из файла настроек"""
        self.log = self._config.get(
            'General', 'history', fallback='activities.log')
        for section in self._config:
            if 'Activity' in section:
                self.add_exercise(section)

    @pyqtSlot(str, int)
    def add_exercise(self, activity):
        self._exercises.add(activity)
        self.exercisesChanged.emit()

    @pyqtProperty(str, notify=exercisesChanged)
    def current_exercise(self):
        return self._current_exercise

    @current_exercise.setter
    def current_exercise(self, value):
        if self._current_exercise != value:
            self._current_exercise = value
            self.exercisesChanged.emit()

    def on_exercisesChanged(self):
        self.repeates = self._config.getint(
            self.current_exercise, 'Количество подходов', fallback=1)
        self.rest_time = self._config.getint(
            self.current_exercise, 'Время отдыха (сек)', fallback=100)
        self.notification_time = self._config.getint(
            self.current_exercise, 'Уведомлять за (сек)', fallback=10)
        self.repetitions_num = self._config.getint(
            self.current_exercise, 'Повторений', fallback=10)

    @pyqtProperty('QVariantList', notify=exercisesChanged)
    def exercise_list(self):
        return list(self._exercises)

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
            self.writeLog(self.current_exercise)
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
        """Сохранение изменений"""
        section = self._current_exercise
        self._config.set(section, 'Количество подходов', str(self.repeates))
        self._config.set(section, 'Время отдыха (сек)', str(self.rest_time))
        self._config.set(section, 'Уведомлять за (сек)', str(self.notification_time))
        self._config.set(section, 'Повторений', str(self._repetitions_num))
        self.settings.save()

    @pyqtSlot()
    def open_history(self):
        """Открыть лог файл в Notepad"""
        os.system(f'notepad "{self.log}"')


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
        self._amount += count

        try:
            with open(self.log, mode='+a', encoding='utf-8') as f:
                if self._current_approach == self.repeates:
                    f.write(
                        f'\nТренировка завершена: {self._amount} повторений\n\n')
                elif count == 0:
                    f.write(
                        f'{current_datetime.strftime('%Y-%m-%d %H:%M:%S')} \t {name} (отдых {self.rest_time} сек)\n')
                else:
                    f.write(
                        f'повторений: {count}; время выполнения: {time} сек\n')
        except Exception as e:
            print(e)

    @pyqtProperty(int, notify=repeatesChanged)
    def repeates(self):
        return self._repeates
    
    @pyqtProperty(int, notify=repetitionsChanged)
    def repetitions_num(self):
        return self._repetitions_num
    
    @repetitions_num.setter
    def repetitions_num(self, value):
        if self._repetitions_num != value:
            self._repetitions_num = value
            self.repetitionsChanged.emit(value)

    @repeates.setter
    def repeates(self, value):
        if self._repeates != value:
            self._repeates = value
            self.repeatesChanged.emit()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    appConfig = config.AppConfig()
    tabata = TabataTimer(appConfig)

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty('tabata', tabata)
    engine.load('main.qml')

    sys.exit(app.exec())
