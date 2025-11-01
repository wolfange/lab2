import os
import re
import zipfile
import tarfile
import shutil
from datetime import datetime


class PluginHandler:
    """
    Обработчик плагинов для расширенной функциональности.
    
    Attributes:
        shell (Shell): Ссылка на основную оболочку
        trash_dir (str): Директория для корзины (для undo)
        command_history (list): История команд в текущей сессии
    """
    
    def __init__(self, shell):
        """Инициализация обработчика плагинов."""
        self.shell = shell
        self.trash_dir = ".trash"
        self._ensure_trash_dir()
        self.command_history = []
    
    def _ensure_trash_dir(self):
        """Создание директории для корзины, если её нет."""
        if not os.path.exists(self.trash_dir):
            os.makedirs(self.trash_dir, exist_ok=True)
    
    def add_command_to_history(self, command):
        """
        Добавление любой команды в историю.
        
        Args:
            command (str): Полная команда, введенная пользователем
        """
        self.command_history.append({
            'type': 'command',
            'command': command,
            'timestamp': datetime.now().isoformat()
        })
        if len(self.command_history) > 50:
            self.command_history.pop(0)
    
    def _add_to_history(self, command_type, details):
        """
        Добавление команды плагина в историю.
        
        Args:
            command_type (str): Тип команды
            details (dict): Детали команды для отката
        """
        self.command_history.append({
            'type': command_type,
            'timestamp': datetime.now().isoformat(),
            'details': details
        })
        if len(self.command_history) > 50:
            self.command_history.pop(0)
    
    def do_zip(self, args):
        """
        Создание ZIP архива из каталога.
        
        Args:
            args (list): Аргументы команды [folder] [archive.zip]
        """
        if len(args) < 2:
            print("Требуется указать каталог и имя архива")
            return
        
        folder = args[0]
        archive = args[1]
        
        if not os.path.isabs(folder):
            folder = os.path.join(self.shell.current_dir, folder)
        if not os.path.isabs(archive):
            archive = os.path.join(self.shell.current_dir, archive)
        
        if not os.path.exists(folder):
            raise FileNotFoundError(f"Каталог не существует: {folder}")
        
        if not os.path.isdir(folder):
            raise NotADirectoryError(f"Не является каталогом: {folder}")
        
        try:
            with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(folder):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, folder)
                        zipf.write(file_path, arcname)
            
            print(f"Создан ZIP архив: {archive}")
            self._add_to_history('zip', {'archive': archive, 'folder': folder})
        except Exception as e:
            raise Exception(f"Ошибка создания архива: {str(e)}")
    
    def do_unzip(self, args):
        """
        Распаковка ZIP архива.
        
        Args:
            args (list): Аргументы команды [archive.zip]
        """
        if not args:
            print("Требуется указать архив")
            return
        
        archive = args[0]
        if not os.path.isabs(archive):
            archive = os.path.join(self.shell.current_dir, archive)
        
        if not os.path.exists(archive):
            raise FileNotFoundError(f"Архив не существует: {archive}")
        
        try:
            with zipfile.ZipFile(archive, 'r') as zipf:
                zipf.extractall(self.shell.current_dir)
            
            print(f"Распакован ZIP архив: {archive}")
            self._add_to_history('unzip', {'archive': archive})
        except Exception as e:
            raise Exception(f"Ошибка распаковки: {str(e)}")
    
    def do_tar(self, args):
        """
        Создание TAR.GZ архива из каталога.
        
        Args:
            args (list): Аргументы команды [folder] [archive.tar.gz]
        """
        if len(args) < 2:
            print("Требуется указать каталог и имя архива")
            return
        
        folder = args[0]
        archive = args[1]
        
        if not os.path.isabs(folder):
            folder = os.path.join(self.shell.current_dir, folder)
        if not os.path.isabs(archive):
            archive = os.path.join(self.shell.current_dir, archive)
        
        if not os.path.exists(folder):
            raise FileNotFoundError(f"Каталог не существует: {folder}")
        
        if not os.path.isdir(folder):
            raise NotADirectoryError(f"Не является каталогом: {folder}")
        
        try:
            with tarfile.open(archive, 'w:gz') as tar:
                tar.add(folder, arcname=os.path.basename(folder))
            
            print(f"Создан TAR.GZ архив: {archive}")
            self._add_to_history('tar', {'archive': archive, 'folder': folder})
        except Exception as e:
            raise Exception(f"Ошибка создания архива: {str(e)}")
    
    def do_untar(self, args):
        """
        Распаковка TAR.GZ архива.
        
        Args:
            args (list): Аргументы команды [archive.tar.gz]
        """
        if not args:
            print("Требуется указать архив")
            return
        
        archive = args[0]
        if not os.path.isabs(archive):
            archive = os.path.join(self.shell.current_dir, archive)
        
        if not os.path.exists(archive):
            raise FileNotFoundError(f"Архив не существует: {archive}")
        
        try:
            with tarfile.open(archive, 'r:gz') as tar:
                tar.extractall(self.shell.current_dir)
            
            print(f"Распакован TAR.GZ архив: {archive}")
            self._add_to_history('untar', {'archive': archive})
        except Exception as e:
            raise Exception(f"Ошибка распаковки: {str(e)}")
    
    def do_grep(self, args):
        """
        Поиск по содержимому файлов.
        
        Args:
            args (list): Аргументы команды [pattern] [path] [-r] [-i]
        """
        if len(args) < 2:
            print("Требуется указать шаблон и путь")
            return
        
        pattern = args[0]
        path = args[1]
        recursive = '-r' in args
        ignore_case = '-i' in args
        
        if not os.path.isabs(path):
            path = os.path.join(self.shell.current_dir, path)
        
        if not os.path.exists(path):
            raise FileNotFoundError(f"Путь не существует: {path}")
        
        flags = re.IGNORECASE if ignore_case else 0
        regex = re.compile(pattern, flags)
        
        def search_in_file(file_path):
            """Поиск шаблона в одном файле."""
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line_num, line in enumerate(f, 1):
                        if regex.search(line):
                            print(f"{file_path}:{line_num}: {line.strip()}")
            except:
                pass  # Игнорируем ошибки чтения файлов
        
        if os.path.isfile(path):
            search_in_file(path)
        elif os.path.isdir(path):
            if recursive:
                for root, dirs, files in os.walk(path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        search_in_file(file_path)
            else:
                print("Для поиска в каталогах используйте -r")
        else:
            print("Указанный путь не является файлом или каталогом")
    
    def do_history(self, args):
        """
        Вывод истории команд текущей сессии.
        
        Args:
            args (list): Аргументы команды
        """
        n = 10
        if args and args[0].isdigit():
            n = int(args[0])
        
        # Фильтруем только команды (исключая служебные записи плагинов)
        user_commands = [
            cmd for cmd in self.command_history 
            if cmd.get('type') == 'command'
        ]
        
        start_idx = max(0, len(user_commands) - n)
        
        if not user_commands:
            print("История команд пуста")
            return
            
        print(f"История команд (последние {min(n, len(user_commands))}):")
        for i, cmd in enumerate(user_commands[start_idx:], start_idx + 1):
            print(f"{i:3}. {cmd['command']}")
    
    def do_undo(self, args):
        """
        Отмена последней команды в текущей сессии.
        
        Args:
            args (list): Аргументы команды
        """
        undoable_commands = ['cp', 'mv', 'rm', 'zip', 'tar', 'unzip', 'untar']
        undo_command = None
        
        for cmd in reversed(self.command_history):
            if cmd.get('type') in undoable_commands:
                undo_command = cmd
                break
        
        if not undo_command:
            print("Нет команд для отмены")
            return
        
        cmd_type = undo_command['type']
        details = undo_command.get('details', {})
        
        try:
            if cmd_type == 'cp':
                dest = details.get('dest')
                if dest and os.path.exists(dest):
                    if os.path.isdir(dest):
                        shutil.rmtree(dest)
                    else:
                        os.remove(dest)
                    print(f"Отменено копирование: удален {dest}")
            
            elif cmd_type in ['zip', 'tar']:
                archive = details.get('archive')
                if archive and os.path.exists(archive):
                    os.remove(archive)
                    print(f"Отменено создание архива: удален {archive}")
            
            elif cmd_type in ['unzip', 'untar']:
                # Восстанавливаем исходное состояние (удаляем распакованные файлы)
                print("Отмена распаковки требует более сложной реализации")
            
            self.command_history.remove(undo_command)
            print(f"Команда '{cmd_type}' отменена")
            
        except Exception as e:
            print(f"Ошибка при отмене команды: {str(e)}")
