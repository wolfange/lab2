import os
import tempfile
import unittest
from shell.core import Shell


class TestShellCommands(unittest.TestCase):
    """Тесты для основных команд оболочки."""
    
    def setUp(self):
        """Создание временной директории для тестов."""
        self.test_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.test_dir)
        
        with open('test_file.txt', 'w') as f:
            f.write('Hello, World!')
        
        os.makedirs('test_dir', exist_ok=True)
        with open('test_dir/nested_file.txt', 'w') as f:
            f.write('Nested content')
    
    def tearDown(self):
        """Очистка после тестов."""
        os.chdir(self.original_dir)
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_ls_command(self):
        """Тест команды ls."""
        shell = Shell()
        
        # Проверяем список файлов в текущей директории
        shell.command_handler.do_ls([])
        
        # Проверяем с путем
        shell.command_handler.do_ls(['.'])
    
    def test_cd_command(self):
        """Тест команды cd."""
        shell = Shell()
        
        # Переход в существующий каталог
        shell.command_handler.do_cd(['test_dir'])
        self.assertIn('test_dir', shell.current_dir)
        
        # Возврат назад
        shell.command_handler.do_cd(['..'])
        self.assertEqual(shell.current_dir, self.test_dir)
    
    def test_cat_command(self):
        """Тест команды cat."""
        shell = Shell()
        
        # Чтение существующего файла
        shell.command_handler.do_cat(['test_file.txt'])
    
    def test_cp_command(self):
        """Тест команды cp."""
        shell = Shell()
        
        # Копирование файла
        shell.command_handler.do_cp(['test_file.txt', 'test_file_copy.txt'])
        self.assertTrue(os.path.exists('test_file_copy.txt'))


if __name__ == '__main__':
    unittest.main()
