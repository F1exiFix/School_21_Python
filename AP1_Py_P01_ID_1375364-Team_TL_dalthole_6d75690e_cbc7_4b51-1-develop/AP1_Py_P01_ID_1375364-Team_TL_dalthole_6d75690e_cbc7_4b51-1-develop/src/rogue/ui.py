import curses
import math
from .domain import Game, visible
from .domain import name, item_name
ITEM_GLYPH = {'food': '%', 'elixir': '!', 'scroll': '?', 'weapon': ')', 'key': 'k', 'treasure': '$'}
PAIRS = {'z': 2, 'v': 3, 'o': 4, 'g': 1, 's': 1, 'm': 1, 'red': 3, 'green': 2, 'blue': 5}

class App:

    def __init__(self, screen, repository, seed=None):
        self.screen = screen
        self.repo = repository
        self.seed = seed
        self.game = None
        self.mode3d = False
        self.facing = 0
        self.colors = False
        self.notice = ''
        screen.keypad(True)
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        if curses.has_colors():
            curses.start_color()
            try:
                curses.use_default_colors()
                bg = -1
            except curses.error:
                bg = curses.COLOR_BLACK
            for i, c in enumerate([curses.COLOR_WHITE, curses.COLOR_GREEN, curses.COLOR_RED, curses.COLOR_YELLOW, curses.COLOR_CYAN], 1):
                curses.init_pair(i, c, bg)
            self.colors = True

    def get_key(self):
        return normalize_key(self.screen.get_wch())

    def put(self, y, x, text, pair=1, bold=False):
        h, w = self.screen.getmaxyx()
        if not 0 <= y < h or x >= w:
            return
        text = str(text)
        if x < 0:
            text = text[-x:]
            x = 0
        attr = curses.color_pair(pair) if self.colors else 0
        if bold:
            attr |= curses.A_BOLD
        try:
            self.screen.addnstr(y, x, text, max(0, w - x - 1), attr)
        except curses.error:
            pass

    def title(self, sub):
        self.screen.erase()
        self.put(1, 3, 'R O G U E  /  Д В А Д Ц А Т Ь   О Д И Н', 4, True)
        self.put(2, 3, sub, 5)
        self.put(3, 3, '-' * 72, 5)

    def modal(self, title, lines):
        offset = 0
        while True:
            self.title(title)
            h, w = self.screen.getmaxyx()
            page = max(1, h - 7)
            for y, line in enumerate(lines[offset:offset + page], 5):
                self.put(y, 3, line)
            self.put(h - 1, 3, '↑/↓: прокрутка    Esc / Enter: закрыть', 5)
            self.screen.refresh()
            key = self.get_key()
            if key in (27, 10, 13, ord('q')):
                return
            if key in (curses.KEY_DOWN, ord('s')):
                offset = min(max(0, len(lines) - page), offset + 1)
            if key in (curses.KEY_UP, ord('w')):
                offset = max(0, offset - 1)
            if key == curses.KEY_NPAGE:
                offset = min(max(0, len(lines) - page), offset + page)
            if key == curses.KEY_PPAGE:
                offset = max(0, offset - page)

    def help(self):
        self.modal('СПРАВОЧНИК ПУТЕШЕСТВЕННИКА', ['ЦЕЛЬ: найдите > на каждом этаже и выберитесь с 21-го этажа.', 'W A S D / стрелки: движение. Шаг в противника — атака.', '. или пробел: ждать. H: оружие, J: еда, K: эликсиры, E: свитки.', 'Выбор предмета: 1–9. H, затем 0: убрать оружие в рюкзак.', 'При замене оружия старое падает на свободную соседнюю клетку.', 'I: рюкзак. Tab: 2D / 3D. ?: справка. Q: сохранить и выйти в меню.', '3D: W вперёд, S назад, A/D поворот, стрелки — движение и шаг вбок.', 'Поворот в 3D тратит ход. Просмотр меню и отмена действия — нет.', 'Русская раскладка работает: ЦФЫВ — движение, Р/О/Л/У — предметы.', '', '@ герой   | стена   . пол   # коридор   + дверь   > выход', '% еда   ! эликсир   ? свиток   ) оружие   k цветной ключ', 'Для красной, зелёной и голубой двери нужен ключ того же цвета.', 'Ключи не расходуются и не занимают место в рюкзаке.', 'Золото можно получить ТОЛЬКО за победу над врагом.', '', 'z Зомби: живучий и неповоротливый; ходит по одной клетке.', 'v Вампир: уклоняется от первой атаки, снижает максимум здоровья.', 'g Призрак: телепортируется по комнате; до боя становится невидимым.', 'o Огр: ходит по две клетки; отдыхает после атаки, затем бьёт без промаха.', 's Змей-маг: меняет диагональное направление; может усыпить на ход.', 'm Мимик: выглядит как еда, пока не начнёт преследование или бой.', 'Преследующие монстры идут кратчайшим путём по соседним клеткам.', '', 'Еда лечит. Свитки повышают характеристику навсегда.', 'Эликсиры действуют 30 ходов. Рост максимума здоровья также лечит.', 'В рюкзаке 9 мест ДЛЯ КАЖДОГО типа предметов. Золото — одна стопка.', 'Видны только открытые враги и предметы. В старых комнатах — лишь стены.', 'Сложность новых этажей немного зависит от здоровья и темпа игры.', '', 'Автосохранение: новый этаж и Q. Продолжение восстанавливает состояние.', 'Смерть окончательна: сохранение удаляется, новый поход начинается с нуля.', 'Рекорды учитывают приостановленные и прерванные походы без дубликатов.'])

    def leaderboard(self):
        try:
            rows = self.repo.scores()
        except ValueError as e:
            self.modal('ОШИБКА ТАБЛИЦЫ РЕКОРДОВ', [str(e)])
            return
        lines = ['Золото Этаж   Враги Еда Эликс Свитки  Атаки Удары  Шаги  Ходы  Итог']
        for r in rows:
            lines.append(f"{r['treasure']:6} {r['level']:3}/21 {r['kills']:5} {r['food']:4} {r['elixirs']:4} {r['scrolls']:5} {r['attacks']:7} {r['hits_taken']:4} {r['tiles']:5} {r['turns']:5}  {name(r['outcome'])}")
            lines.append('  ' + r['date'])
        if not rows:
            lines.append('Завершённых или сохранённых походов пока нет.')
        self.modal('ЗАЛ СЛАВЫ / по количеству золота', lines)

    def menu(self):
        while True:
            self.title('Пошаговое путешествие по 21 случайно созданному этажу')
            lines = ['[N / Т] Новый поход', '[R / К] Продолжить сохранённый поход', '[T / Е] Зал славы', '[?] Управление и справочник', '[Q] Quit']
            for i, line in enumerate(lines):
                self.put(6 + i * 2, 6, line, 1, True)
            self.put(18, 6, 'Время ждёт. Подземелье — нет. Каждый шаг решаете вы.', 5)
            self.put(20, 6, self.notice, 4)
            self.screen.refresh()
            k = self.get_key()
            try:
                if k in (ord('n'), ord('N')):
                    if self.repo.save_path.exists():
                        try:
                            old = self.repo.load()
                        except ValueError as e:
                            self.modal('ОШИБКА СОХРАНЕНИЯ', [str(e), 'Для новой игры переместите или удалите повреждённый save.json.'])
                            continue
                        self.title('Начать заново вместо сохранённого похода?')
                        self.put(6, 4, 'Y / Н: записать прежний поход как прерванный и начать заново. Иначе — отмена.', 4)
                        self.screen.refresh()
                        if self.get_key() not in (ord('y'), ord('Y')):
                            continue
                        self.repo.record(old, 'abandoned')
                    self.game = Game(self.seed)
                    self.mode3d = False
                    self.facing = 0
                    self.repo.save(self.game)
                    self.play()
                elif k in (ord('r'), ord('R')):
                    self.game = self.repo.load()
                    if self.game.status != 'playing':
                        self.notice = 'Этот поход уже завершён.'
                        continue
                    self.play()
                elif k in (ord('t'), ord('T')):
                    self.leaderboard()
                elif k == ord('?'):
                    self.help()
                elif k in (ord('q'), ord('Q'), 27):
                    return
            except (OSError, ValueError) as e:
                self.modal('ОШИБКА ФАЙЛА', [str(e), 'Прогресс не сброшен. Проверьте права доступа к папке сохранений.'])

    def glyph(self, p, sight):
        g = self.game
        level = g.level
        if p == g.player.pos:
            return ('@', 5, True)
        if p not in sight:
            if p not in level.seen:
                return (' ', 1, False)
            t = level.tiles.get(p, ' ')
            return (t if t in ('|', '+', '#') else ' ', 1, False)
        if p in level.locks:
            return ('+', PAIRS[level.locks[p]], True)
        for e in level.enemies:
            if e.pos == p and (not e.invisible):
                return ('%' if e.type == 'm' and (not e.engaged) else e.type, PAIRS[e.type], True)
        if p in level.items:
            item = level.items[p]
            return (ITEM_GLYPH[item.type], PAIRS.get(item.subtype, 4), True)
        if p == level.exit:
            return ('>', 5, True)
        return (level.tiles.get(p, ' '), 1, False)

    def map2d(self, sight, oy=5, ox=3):
        for y in range(27):
            for x in range(69):
                ch, color, bold = self.glyph((x, y), sight)
                self.put(y + oy, x + ox, ch, color, bold)

    def ray3d(self, sight):
        g = self.game
        p = g.player.pos
        width, height = (66, 25)
        angle = self.facing * math.pi / 2 - math.pi / 2
        zbuffer = []
        for x in range(width):
            ray = angle + (x / (width - 1) - 0.5) * math.pi / 3
            dx, dy = (math.cos(ray), math.sin(ray))
            dist = 0.05
            cell = p
            while dist < 22:
                rx, ry = (p[0] + 0.5 + dx * dist, p[1] + 0.5 + dy * dist)
                cell = (int(math.floor(rx)), int(math.floor(ry)))
                if not g.level.walkable(cell, g.player.keys):
                    break
                dist += 0.04
            projected = max(0.1, dist * math.cos(ray - angle))
            zbuffer.append(dist)
            wall = min(height, int(height / projected))
            top = (height - wall) // 2
            locked = cell in g.level.locks and g.level.locks[cell] not in g.player.keys
            color = PAIRS[g.level.locks[cell]] if locked else 1
            frac = (rx if abs(rx - round(rx)) > abs(ry - round(ry)) else ry) % 1
            for y in range(height):
                if top <= y < top + wall:
                    mortar = int((y - top) / max(1, wall) * 8) % 4 == 0
                    ch = '+' if locked else '#' if dist < 4 else ':' if dist < 9 else '.'
                    if mortar or frac < 0.1:
                        ch = '|' if frac < 0.1 else '-'
                else:
                    ch = '.' if y > height // 2 and (x + y) % 4 == 0 else ' '
                self.put(5 + y, 3 + x, ch, color, dist < 3)
        sprites = []
        for pos in sight:
            ch, color, bold = self.glyph(pos, sight)
            if ch in (' ', '|', '.', '#', '+', '@'):
                continue
            delta = (pos[0] - p[0], pos[1] - p[1])
            distance = math.hypot(*delta)
            if distance < 0.1:
                continue
            offset = (math.atan2(delta[1], delta[0]) - angle + math.pi) % (2 * math.pi) - math.pi
            if abs(offset) < math.pi / 6:
                sx = round((offset / (math.pi / 3) + 0.5) * (width - 1))
                if distance <= zbuffer[sx] + 0.6:
                    sprites.append((distance, sx, ch, color))
        for distance, sx, ch, color in sorted(sprites, reverse=True):
            self.put(5 + height // 2, 3 + sx, ch, color, True)
            if distance < 2:
                self.put(5 + height // 2 - 1, 3 + sx, ch, color, True)
        self.put(5, 72, 'МИНИ-КАРТА / ' + ['С', 'В', 'Ю', 'З'][self.facing], 5, True)
        for y in range(13):
            for x in range(23):
                pos = (p[0] + x - 11, p[1] + y - 6)
                ch, color, bold = self.glyph(pos, sight)
                self.put(7 + y, 72 + x, ch, color, bold)

    def draw(self):
        g = self.game
        p = g.player
        s = g.stats
        self.title(f'ЭТАЖ {g.level.number:02}/21     ЗОЛОТО {s.treasure}     ХОД {s.turns}     ' + ('3D' if self.mode3d else '2D'))
        self.put(4, 3, f"ЗД {p.health}/{p.maximum_health}   СИЛ {p.strength}   ЛОВ {p.dexterity}   Оружие: {(name(p.weapon.subtype) if p.weapon else 'пустые руки')}", 2 if p.health > p.maximum_health * 0.3 else 3, True)
        sight = visible(g.level, p.pos, p.keys)
        if self.mode3d:
            self.ray3d(sight)
        else:
            self.map2d(sight)
            self.put(6, 74, 'РЮКЗАК', 5, True)
            for y, kind, key in [(8, 'weapon', 'H'), (10, 'food', 'J'), (12, 'elixir', 'K'), (14, 'scroll', 'E')]:
                self.put(y, 74, f'{key} {name(kind)}: {len(p.backpack.of_type(kind))}/9')
            self.put(17, 74, 'КЛЮЧИ', 5, True)
            for i, c in enumerate(p.keys):
                self.put(19 + i, 74, name(c), PAIRS[c])
            self.put(24, 74, f'Побед: {s.kills}', 4)
            self.put(26, 74, f'Эффекты: {len(p.effects)}', 4)
        for y, line in enumerate(g.messages[-3:], 33):
            self.put(y, 3, line, 4)
        self.put(37, 3, 'WASD Ход | H J K E Предметы | . Ждать | I Рюкзак | Tab 3D | ? Справка | Q Меню', 5)
        self.screen.refresh()

    def inventory(self, kind=None):
        p = self.game.player
        if kind is None:
            lines = []
            for category in ['weapon', 'food', 'elixir', 'scroll', 'treasure']:
                lines.append(name(category).upper())
                lines.extend(('  ' + self.describe(i) for i in p.backpack.of_type(category)))
            lines += ['', 'АКТИВНЫЕ ЭЛИКСИРЫ'] + [f'{name(a).capitalize()}: +{v}, осталось ходов: {t}' for a, v, t in p.effects]
            self.modal('РЮКЗАК', lines)
            return
        self.title('ИСПОЛЬЗОВАТЬ: ' + name(kind).upper() + ' / выбор 1–9, Esc — отмена')
        if kind == 'weapon':
            self.put(5, 4, '0. Пустые руки (убрать текущее оружие в рюкзак)')
        items = p.backpack.of_type(kind)
        for i, item in enumerate(items, 1):
            self.put(6 + i, 4, f'{i}. {self.describe(item)}', 4)
        if not items:
            self.put(7, 4, 'Нет предметов этого типа: ' + name(kind) + '.')
        self.screen.refresh()
        key = self.get_key()
        if ord('0') <= key <= ord('9'):
            self.game.use(kind, key - ord('0'))

    @staticmethod
    def describe(item):
        extra = []
        for attr, label in [('health', 'здоровье'), ('maximum_health', 'макс. здоровье'), ('dexterity', 'ловкость'), ('strength', 'сила'), ('value', 'золото')]:
            if getattr(item, attr):
                extra.append(f'+{getattr(item, attr)} {label}')
        return item_name(item.subtype, item.type).capitalize() + ' / ' + ', '.join(extra) + (' (30 ходов)' if item.type == 'elixir' else '')

    def play(self):
        g = self.game
        while g.status == 'playing':
            h, w = self.screen.getmaxyx()
            if h < 39 or w < 100:
                self.screen.erase()
                self.put(1, 1, f'Увеличьте окно до 100 × 39 символов (сейчас {w} × {h}).', 4)
                self.put(3, 1, 'Cmd− уменьшает шрифт. Q / Й: сохранить и вернуться в меню.')
                self.screen.refresh()
                if self.get_key() in (ord('q'), ord('Q'), 27):
                    self.repo.save(g)
                    self.repo.record(g, 'suspended')
                    return
                continue
            self.draw()
            key = self.get_key()
            if 65 <= key <= 90:
                key += 32
            if key in (ord('q'), 27):
                self.repo.save(g)
                self.repo.record(g, 'suspended')
                return
            if key == ord('?'):
                self.help()
                continue
            if key == ord('i'):
                self.inventory()
                continue
            if key == 9:
                self.mode3d = not self.mode3d
                continue
            if key in [ord(c) for c in 'hjke']:
                self.inventory(dict(h='weapon', j='food', k='elixir', e='scroll')[chr(key)])
            elif key in (ord('.'), ord(' ')):
                g.step(0, 0)
            elif self.mode3d and key in (ord('a'), ord('d')):
                if g.player.sleep:
                    g.step(0, 0)
                else:
                    self.facing = (self.facing + (1 if key == ord('d') else -1)) % 4
                    g.tick()
            elif key in (ord('w'), ord('a'), ord('s'), ord('d'), curses.KEY_UP, curses.KEY_DOWN, curses.KEY_LEFT, curses.KEY_RIGHT):
                dirs = {ord('w'): (0, -1), ord('s'): (0, 1), ord('a'): (-1, 0), ord('d'): (1, 0), curses.KEY_UP: (0, -1), curses.KEY_DOWN: (0, 1), curses.KEY_LEFT: (-1, 0), curses.KEY_RIGHT: (1, 0)}
                dx, dy = dirs[key]
                if self.mode3d:
                    for _ in range(self.facing):
                        dx, dy = (-dy, dx)
                g.step(dx, dy)
            if g.checkpoint:
                self.repo.save(g)
                g.checkpoint = False
        self.repo.record(g)
        self.repo.clear_save()
        self.modal('ПОБЕДА' if g.status == 'won' else 'ВЫ ПОГИБЛИ', ['Вы выбрались из подземелья, пройдя все 21 этаж!' if g.status == 'won' else 'Подземелье забрало ещё одного искателя приключений.', f'Золото: {g.stats.treasure}    Этаж: {g.stats.level}    Побед: {g.stats.kills}', 'Результат сохранён. Enter: вернуться в меню.', 'Нажмите N / Т в меню, чтобы начать новый поход с первого этажа.'])

RU_KEYS = {'й': 'q', 'ц': 'w', 'у': 'e', 'к': 'r', 'е': 't', 'н': 'y', 'г': 'u', 'ш': 'i', 'щ': 'o', 'з': 'p', 'х': '[', 'ъ': ']', 'ф': 'a', 'ы': 's', 'в': 'd', 'а': 'f', 'п': 'g', 'р': 'h', 'о': 'j', 'л': 'k', 'д': 'l', 'ж': ';', 'э': "'", 'я': 'z', 'ч': 'x', 'с': 'c', 'м': 'v', 'и': 'b', 'т': 'n', 'ь': 'm', 'б': ',', 'ю': '.'}

def normalize_key(key):
    if isinstance(key, int):
        return key
    key = key.lower()
    return ord(RU_KEYS.get(key, key))
