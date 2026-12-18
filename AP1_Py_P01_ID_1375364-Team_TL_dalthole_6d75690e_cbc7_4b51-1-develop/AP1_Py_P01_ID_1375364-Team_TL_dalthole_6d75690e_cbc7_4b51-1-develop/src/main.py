import argparse
import locale
from pathlib import Path
import sys

def main():
    locale.setlocale(locale.LC_ALL, '')
    parser = argparse.ArgumentParser(description='Rogue: Двадцать один / приключение в подземелье', add_help=False)
    parser.add_argument('-h', '--help', action='help', help='Показать справку и выйти')
    parser._optionals.title = 'Параметры'
    parser.add_argument('--seed', type=int, help='Число для воспроизводимой генерации нового похода')
    parser.add_argument('--data-dir', type=Path, default=Path(__file__).resolve().parent / 'saves', help='Папка сохранений и рекордов')
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error('Требуется Python версии 3.10 или новее')
    import curses
    from rogue.data import Repository
    from rogue.ui import App
    repo = Repository(args.data_dir)
    active = []

    def run(screen):
        app = App(screen, repo, args.seed)
        active.append(app)
        app.menu()
    try:
        curses.wrapper(run)
    except KeyboardInterrupt:
        if active and active[0].game and (active[0].game.status == 'playing'):
            repo.save(active[0].game)
            repo.record(active[0].game, 'suspended')
        print('\nПоход сохранён. Запустите игру снова и нажмите R / К для продолжения.')
    except curses.error as e:
        print('Ошибка терминала:', e, '\nИспользуйте Терминал с TERM=xterm-256color.', file=sys.stderr)
        return 1
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
