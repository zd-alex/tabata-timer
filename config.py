import configparser
import os

class AppConfig:
    def __init__(self, config_file='config.ini'):
        self.config = configparser.ConfigParser()
        self.config.optionxform = str
        self.config_file = config_file
        self.load_config()
    
    def load_config(self):
        """Загрузка конфигурации из файла"""
        if not os.path.exists(self.config_file):
            self.create_default_config()
        
        self.config.read(self.config_file, encoding='utf-8')
    
    def create_default_config(self):
        """Создание конфигурационного файла с настройками по умолчанию"""
        self.config['General'] = {
            'debug': 'False',
            'log_level': 'INFO',
            'history': 'activities.log'
        }     
        # self.config['Database'] = {
        #     'host': 'localhost',
        #     'port': '5432',
        #     'name': 'myapp_db',
        #     'user': 'admin',
        #     'password': 'secret'
        # }        
        self.config['Activity: Выпрыгивания'] = {
            'Количество подходов': '1',
            'Время отдыха (сек)': '60',
            'Уведомлять за (сек)': '5',
            'Повторений': '25',
        }
        self.config['Activity: Отжимания'] = {
            'Количество подходов': '1',
            'Время отдыха (сек)': '90',
            'Уведомлять за (сек)': '5',
            'Повторений': '25',
        }
        self.config['Activity: Пресс'] = {
            'Количество подходов': '1',
            'Время отдыха (сек)': '60',
            'Уведомлять за (сек)': '5',
            'Повторений': '25',
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            self.config.write(f)
    
    def get(self, section, option, fallback=None):
        """Получить значение настройки"""
        return self.config.get(section, option, fallback=fallback)
    
    def getint(self, section, option, fallback=None):
        """Получить целочисленное значение"""
        return self.config.getint(section, option, fallback=fallback)
    
    def getfloat(self, section, option, fallback=None):
        """Получить значение с плавающей точкой"""
        return self.config.getfloat(section, option, fallback=fallback)
    
    def getboolean(self, section, option, fallback=None):
        """Получить булево значение"""
        return self.config.getboolean(section, option, fallback=fallback)
    
    def set(self, section, option, value):
        """Установить значение настройки"""
        if section not in self.config:
            self.config[section] = {}
        self.config[section][option] = str(value)
    
    def save(self):
        """Сохранить конфигурацию в файл"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            self.config.write(f)