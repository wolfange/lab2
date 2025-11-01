import os
import shutil
from shell.plugins import PluginHandler


class CommandHandler:
    """
    Обработчик основных файловых команд.
    
    Attributes:
        shell (Shell): Ссылка на основную оболочку
        plugins (PluginHandler): Обработчик плагинов
    """
    
    def __init__(self, shell):
        """Инициализация обработчика команд."""
        self.shell = shell
        self.plugins = PluginHandler(shell)
    
    def do_ls(self, args):
        """
        Вывод списка файлов и каталогов.
        
        Args:
            args (list): Аргументы команды [-1] и [path]
        """
        path = self.shell.current_dir
        detailed = '-1' in args
        
        # Убираем флаги из аргументов
        clean_args = [arg for arg in args if not arg.startswith('-')]
        
        if clean_args:
            path = clean_args[0]
            if not os.path.isabs(path):
                path = os.path.join(self.shell.current_dir, path)
        
        if not os.path.exists(path):
            raise FileNotFoundError(f"Каталог не существует: {path}")
        
        if not os.path.isdir(path):
            raise NotADirectoryError(f"Не является каталогом: {path}")
        
        items = os.listdir(path)
        
        if detailed:
            for item in items:
                item_path = os.path.join(path, item)
                stat = os.stat(item_path)
                size = stat.st_size
                mtime = stat.st_mtime
                mode = stat.st_mode
                
                print(f"{item:20} {size:8} {mtime:.0f} {mode:o}")
        else:
            for item in items:
                print(item)
    
    def do_cd(self, args):
        """
        Смена текущей директории.
        
        Args:
            args (list): Аргументы команды [path]
        """
        if not args:
            print("Требуется указать путь")
            return
        
        path = args[0]
        
        # Обработка специальных путей
        if path == "..":
            new_path = os.path.dirname(self.shell.current_dir)
        elif path == "~":
            new_path = os.path.expanduser("~")
        else:
            if not os.path.isabs(path):
                path = os.path.join(self.shell.current_dir, path)
            new_path = path
        
        if not os.path.exists(new_path):
            raise FileNotFoundError(f"Каталог не существует: {new_path}")
        
        if not os.path.isdir(new_path):
            raise NotADirectoryError(f"Не является каталогом: {new_path}")
        
        self.shell.current_dir = os.path.abspath(new_path)
        print(f"Текущий каталог: {self.shell.current_dir}")
    
    def do_cat(self, args):
        """
        Вывод содержимого файла.
        
        Args:
            args (list): Аргументы команды [file]
        """
        if not args:
            print("Требуется указать файл")
            return
        
        file_path = args[0]
        if not os.path.isabs(file_path):
            file_path = os.path.join(self.shell.current_dir, file_path)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Файл не существует: {file_path}")
        
        if os.path.isdir(file_path):
            raise IsADirectoryError(f"Является каталогом: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(content)
    
    def do_cp(self, args):
        """
        Копирование файлов и каталогов.
        
        Args:
            args (list): Аргументы команды [-r] [src] [dest]
        """
        if len(args) < 2:
            print("Требуется указать источник и назначение")
            return
        
        recursive = '-r' in args
        clean_args = [arg for arg in args if not arg.startswith('-')]
        
        src = clean_args[0]
        dest = clean_args[1]
        
        if not os.path.isabs(src):
            src = os.path.join(self.shell.current_dir, src)
        if not os.path.isabs(dest):
            dest = os.path.join(self.shell.current_dir, dest)
        
        if not os.path.exists(src):
            raise FileNotFoundError(f"Источник не существует: {src}")
        
        try:
            if os.path.isdir(src):
                if recursive:
                    shutil.copytree(src, dest)
                else:
                    raise IsADirectoryError("Для копирования каталога используйте -r")
            else:
                shutil.copy2(src, dest)
            
            print(f"Успешно скопировано: {src} -> {dest}")
        except Exception as e:
            raise Exception(f"Ошибка копирования: {str(e)}")
    
    def do_mv(self, args):
        """
        Перемещение или переименование файлов/каталогов.
        
        Args:
            args (list): Аргументы команды [src] [dest]
        """
        if len(args) < 2:
            print("Требуется указать источник и назначение")
            return
        
        src = args[0]
        dest = args[1]
        
        if not os.path.isabs(src):
            src = os.path.join(self.shell.current_dir, src)
        if not os.path.isabs(dest):
            dest = os.path.join(self.shell.current_dir, dest)
        
        if not os.path.exists(src):
            raise FileNotFoundError(f"Источник не существует: {src}")
        
        try:
            shutil.move(src, dest)
            print(f"Успешно перемещено: {src} -> {dest}")
        except Exception as e:
            raise Exception(f"Ошибка перемещения: {str(e)}")
    
    def do_rm(self, args):
        """
        Удаление файлов и каталогов.
        
        Args:
            args (list): Аргументы команды [-r] [path]
        """
        if not args:
            print("Требуется указать путь")
            return
        
        recursive = '-r' in args
        clean_args = [arg for arg in args if not arg.startswith('-')]
        
        path = clean_args[0]
        
        # Защита от удаления системных каталогов
        if path in ['/', '..']:
            raise PermissionError("Запрещено удалять системные каталоги")
        
        if not os.path.isabs(path):
            path = os.path.join(self.shell.current_dir, path)
        
        if not os.path.exists(path):
            raise FileNotFoundError(f"Путь не существует: {path}")
        
        # Проверка на корневой каталог
        if os.path.abspath(path) in ['/', os.path.abspath('/')]:
            raise PermissionError("Запрещено удалять корневой каталог")
        
        if os.path.isdir(path):
            if not recursive:
                raise IsADirectoryError("Для удаления каталога используйте -r")
            
            # Подтверждение для удаления каталога
            response = input(f"Удалить каталог '{path}' и всё его содержимое? (y/n): ")
            if response.lower() != 'y':
                print("Отменено")
                return
        
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
            
            print(f"Успешно удалено: {path}")
        except Exception as e:
            raise Exception(f"Ошибка удаления: {str(e)}")
    
    # Методы для плагинов - делегирование к PluginHandler
    
    def do_zip(self, args):
        """Создание ZIP архива."""
        self.plugins.do_zip(args)
    
    def do_unzip(self, args):
        """Распаковка ZIP архива."""
        self.plugins.do_unzip(args)
    
    def do_tar(self, args):
        """Создание TAR.GZ архива."""
        self.plugins.do_tar(args)
    
    def do_untar(self, args):
        """Распаковка TAR.GZ архива."""
        self.plugins.do_untar(args)
    
    def do_grep(self, args):
        """Поиск по содержимому файлов."""
        self.plugins.do_grep(args)
    
    def do_history(self, args):
        """Показать историю команд."""
        self.plugins.do_history(args)
    
    def do_undo(self, args):
        """Отменить последнюю команду."""
        self.plugins.do_undo(args)
