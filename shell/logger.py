import logging
import os
from datetime import datetime


def setup_logger():
    """
    Настройка и возврат логгера для оболочки.
    
    Returns:
        logging.Logger: Настроенный логгер
    """
    logger = logging.getLogger('shell_logger')
    logger.setLevel(logging.INFO)
    
    # Проверяем, нет ли уже обработчиков
    if not logger.handlers:
        # Форматировщик для логов
        formatter = logging.Formatter(
            '[%(asctime)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Обработчик для файла
        file_handler = logging.FileHandler('shell.log', encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # Отключаем propagate, чтобы логи не дублировались в корневой логгер
        logger.propagate = False
    
    return logger
