import os
from shell.commands import CommandHandler
from shell.logger import setup_logger


class Shell:
    """
    Основной класс мини-оболочки.
    
    Attributes:
        current_dir (str): Текущая рабочая директория
        command_handler (CommandHandler): Обработчик команд
        logger: Логгер для записи действий
        running (bool): Флаг работы оболочки
    """
    
    def __init__(self):
        """Инициализация оболочки."""
        self.current_dir = os.getcwd()
        self.command_handler = CommandHandler(self)
        self.logger = setup_logger()
        self.running = True
        
    def run(self):
        """Запуск основного цикла оболочки."""
        while self.running:
            try:
                prompt = f"\n{os.path.basename(self.current_dir)}> "
                command = input(prompt).strip()
                
                if not command:
                    continue
                    
                self.process_command(command)
                
            except EOFError:
                self.exit()
            except KeyboardInterrupt:
                print("\nДля выхода введите 'exit'")
    
    def process_command(self, command):
        """
        Обработка введенной команды.
        
        Args:
            command (str): Введенная пользователем команда
        """
        parts = command.split()
        cmd_name = parts[0].lower()
        args = parts[1:]
        
        self.logger.info(f"Команда: {command}")
        
        # Добавляем все команды в историю
        self.command_handler.plugins.add_command_to_history(command)
        
        if cmd_name in ['exit', 'quit']:
            self.exit()
        elif cmd_name == 'help':
            self.show_help()
        elif hasattr(self.command_handler, f'do_{cmd_name}'):
            try:
                getattr(self.command_handler, f'do_{cmd_name}')(args)
            except Exception as e:
                error_msg = f"Ошибка выполнения: {str(e)}"
                print(error_msg)
                self.logger.error(error_msg)
        else:
            error_msg = f"Неизвестная команда: {cmd_name}"
            print(error_msg)
            self.logger.error(error_msg)
    
    def show_help(self):
        """Вывод справки по командам."""
        help_text = """
Доступные команды:

Файловые операции:
  ls [path] [-1]      - список файлов и каталогов
  cd <path>           - переход в каталог
  cat <file>          - вывод содержимого файла
  cp <src> <dest> [-r]- копирование файла/каталога
  mv <src> <dest>     - перемещение/переименование
  rm <path> [-r]      - удаление файла/каталога

Плагины:
  zip <folder> <archive>    - создание ZIP архива
  unzip <archive>           - распаковка ZIP
  tar <folder> <archive>    - создание TAR.GZ архива
  untar <archive>           - распаковка TAR.GZ
  grep <pattern> <path> [-r][-i] - поиск по содержимому
  history                   - история команд
  undo                      - отмена последней команды

Системные:
  help                    - эта справка
  exit, quit              - выход из оболочки
"""
        print(help_text)
    
    def exit(self):
        """Завершение работы оболочки."""
        self.running = False
        print("До свидания!")
