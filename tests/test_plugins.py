import os
import tempfile
import unittest
from shell.core import Shell


class TestShellPlugins(unittest.TestCase):
    """Тесты для плагинов оболочки."""
    
    def setUp(self):
        """Создание временной директории для тестов."""
        self.test_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.test_dir)
        
        # Создаем тестовые файлы
        with open('test_file.txt', 'w') as f:
            f.write('Hello, World!\nTest line\nAnother test')
        
        os.makedirs('test_dir', exist_ok=True)
    
    def tearDown(self):
        """Очистка после тестов."""
        os.chdir(self.original_dir)
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_grep_plugin(self):
        """Тест плагина grep."""
        shell = Shell()
        
        shell.command_handler.do_grep(['Test', 'test_file.txt'])
    
    def test_zip_plugin(self):
        """Тест плагина zip."""
        shell = Shell()
        
        shell.command_handler.do_zip(['test_dir', 'test.zip'])
        self.assertTrue(os.path.exists('test.zip'))
    
    def test_history_plugin(self):
        """Тест плагина истории."""
        shell = Shell()
        
        shell.command_handler.plugins.add_command_to_history('ls')
        shell.command_handler.plugins.add_command_to_history('cd /tmp')
        
        # Проверяем вывод истории
        shell.command_handler.do_history([])
        
        # Проверяем с ограничением
        shell.command_handler.do_history(['1'])


if __name__ == '__main__':
    unittest.main()
