import sys
from shell.core import Shell


def main():
    """
    Основная функция запуска мини-оболочки.
    """
    shell = Shell()
    
    print("Мини-оболочка запущена. Введите 'help' для списка команд.")
    print("Для выхода введите 'exit' или 'quit'.")
    
    try:
        shell.run()
    except KeyboardInterrupt:
        print("\nВыход из оболочки.")
        sys.exit(0)


if __name__ == "__main__":
    main()
