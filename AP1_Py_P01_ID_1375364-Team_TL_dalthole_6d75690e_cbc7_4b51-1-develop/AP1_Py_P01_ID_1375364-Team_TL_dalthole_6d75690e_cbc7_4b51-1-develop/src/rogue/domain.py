NAMES = {'food': 'еда', 'weapon': 'оружие', 'elixir': 'эликсир', 'scroll': 'свиток', 'treasure': 'сокровища', 'key': 'ключ', 'ration': 'паёк', 'dagger': 'кинжал', 'sword': 'меч', 'axe': 'топор', 'strength': 'сила', 'dexterity': 'ловкость', 'maximum_health': 'максимум здоровья', 'maximum health': 'максимум здоровья', 'red': 'красный', 'green': 'зелёный', 'blue': 'голубой', 'gold': 'золото', 'z': 'Зомби', 'v': 'Вампир', 'g': 'Призрак', 'o': 'Огр', 's': 'Змей-маг', 'm': 'Мимик', 'playing': 'в игре', 'suspended': 'пауза', 'abandoned': 'прерван', 'dead': 'гибель', 'won': 'победа'}

def name(value):
    return NAMES.get(value, value)

def item_name(subtype, kind):
    if kind in ('elixir', 'scroll'):
        stat = {'strength': 'силы', 'dexterity': 'ловкости', 'maximum_health': 'здоровья'}
        return name(kind) + ' ' + stat.get(subtype, name(subtype))
    if kind == 'weapon':
        return name(subtype)
    if kind == 'food':
        return name(subtype)
    if kind == 'key':
        return name(subtype) + ' ключ'
    return name(kind) + ' — ' + name(subtype)

from dataclasses import dataclass, field
from collections import deque
import random
import math
Point = tuple[int, int]
DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]
COLORS = ['red', 'green', 'blue']

def add(a, b):
    return (a[0] + b[0], a[1] + b[1])

@dataclass
class Item:
    type: str
    subtype: str
    health: int = 0
    maximum_health: int = 0
    dexterity: int = 0
    strength: int = 0
    value: int = 0

@dataclass
class Backpack:
    items: list[Item] = field(default_factory=list)

    def of_type(self, kind):
        return [i for i in self.items if i.type == kind]

    def put(self, item):
        if item.type == 'treasure':
            old = self.of_type('treasure')
            if old:
                old[0].value += item.value
                return True
        elif len(self.of_type(item.type)) >= 9:
            return False
        self.items.append(item)
        return True

@dataclass
class Character:
    pos: Point = (0, 0)
    maximum_health: int = 50
    health: int = 50
    dexterity: int = 12
    strength: int = 8
    weapon: Item | None = None
    backpack: Backpack = field(default_factory=Backpack)
    effects: list = field(default_factory=list)
    keys: list[str] = field(default_factory=list)
    sleep: int = 0

@dataclass
class Enemy:
    type: str
    pos: Point
    health: int
    maximum_health: int
    dexterity: int
    strength: int
    hostility: int
    first: bool = True
    engaged: bool = False
    invisible: bool = False
    rest: int = 0
    counter: bool = False
    direction: int = 0

@dataclass
class Room:
    x: int
    y: int
    w: int
    h: int

    def inside(self, p):
        return self.x < p[0] < self.x + self.w - 1 and self.y < p[1] < self.y + self.h - 1

    def contains(self, p):
        return self.x <= p[0] < self.x + self.w and self.y <= p[1] < self.y + self.h

    def cells(self):
        return [(x, y) for y in range(self.y + 1, self.y + self.h - 1) for x in range(self.x + 1, self.x + self.w - 1)]

    @property
    def center(self):
        return (self.x + self.w // 2, self.y + self.h // 2)

@dataclass
class Corridor:
    rooms: tuple[int, int]
    cells: list[Point]

@dataclass
class Level:
    number: int
    rooms: list[Room]
    corridors: list[Corridor]
    tiles: dict[Point, str]
    start: Point
    exit: Point
    start_room: int
    enemies: list[Enemy] = field(default_factory=list)
    items: dict[Point, Item] = field(default_factory=dict)
    locks: dict[Point, str] = field(default_factory=dict)
    seen: set[Point] = field(default_factory=set)
    visited_rooms: set[int] = field(default_factory=set)

    def room_at(self, p):
        return next((i for i, r in enumerate(self.rooms) if r.inside(p)), None)

    def walkable(self, p, keys=()):
        return self.tiles.get(p, '') in ('.', '#', '+') and (p not in self.locks or self.locks[p] in keys)
BASE = {'z': (22, 4, 7, 6), 'v': (26, 17, 8, 10), 'g': (10, 18, 4, 4), 'o': (38, 5, 13, 7), 's': (18, 22, 6, 10), 'm': (28, 18, 5, 4)}

def reachable(level, start, keys=()):
    found = {start}
    q = deque([start])
    while q:
        p = q.popleft()
        for d in DIRS:
            n = add(p, d)
            if n not in found and level.walkable(n, keys):
                found.add(n)
                q.append(n)
    return found

def key_reachable(level):
    keys = set()
    while True:
        cells = reachable(level, level.start, keys)
        more = {i.subtype for p, i in level.items.items() if p in cells and i.type == 'key'}
        if more <= keys:
            return cells
        keys |= more

def generate(number, rng, difficulty=1.0):
    rooms, tiles, corridors = ([], {}, [])
    for row in range(3):
        for col in range(3):
            w, h = (rng.randint(11, 18), rng.randint(5, 7))
            r = Room(col * 23 + rng.randint(1, 22 - w), row * 9 + rng.randint(1, 8 - h), w, h)
            rooms.append(r)
            for y in range(r.y, r.y + r.h):
                for x in range(r.x, r.x + r.w):
                    tiles[x, y] = '.' if r.inside((x, y)) else '|'
    edges = [(i, i + 1) for i in range(9) if i % 3 < 2] + [(i, i + 3) for i in range(6)]
    rng.shuffle(edges)
    parent = list(range(9))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i
    selected = []
    for a, b in edges:
        if root(a) != root(b):
            parent[root(a)] = root(b)
            selected.append((a, b))
        elif rng.random() < 0.25:
            selected.append((a, b))
    for a, b in selected:
        ra, rb = (rooms[a], rooms[b])
        if b == a + 1:
            ya = rng.randint(ra.y + 1, ra.y + ra.h - 2)
            yb = rng.randint(rb.y + 1, rb.y + rb.h - 2)
            xa, xb = (ra.x + ra.w - 1, rb.x)
            mid = (xa + xb) // 2
            points = [(x, ya) for x in range(xa, mid + 1)]
            points += [(mid, y) for y in range(min(ya, yb), max(ya, yb) + 1)]
            points += [(x, yb) for x in range(mid, xb + 1)]
        else:
            xa = rng.randint(ra.x + 1, ra.x + ra.w - 2)
            xb = rng.randint(rb.x + 1, rb.x + rb.w - 2)
            ya, yb = (ra.y + ra.h - 1, rb.y)
            mid = (ya + yb) // 2
            points = [(xa, y) for y in range(ya, mid + 1)]
            points += [(x, mid) for x in range(min(xa, xb), max(xa, xb) + 1)]
            points += [(xb, y) for y in range(mid, yb + 1)]
        for p in points:
            tiles[p] = '+' if tiles.get(p) == '|' else '#'
        corridors.append(Corridor((a, b), list(dict.fromkeys(points))))
    start_room = rng.randrange(9)
    start = rng.choice(rooms[start_room].cells())
    end_room = max((i for i in range(9) if i != start_room), key=lambda i: math.dist(rooms[i].center, start))
    exit_pos = rng.choice(rooms[end_room].cells())
    level = Level(number, rooms, corridors, tiles, start, exit_pos, start_room)
    free = [p for i, r in enumerate(rooms) if i != start_room for p in r.cells() if p != exit_pos]
    rng.shuffle(free)
    doors = [p for p, t in tiles.items() if t == '+']
    rng.shuffle(doors)
    for color, door in zip(COLORS, doors):
        level.locks[door] = color
        cells = key_reachable(level)
        choices = [p for p in free if p in cells]
        if not choices:
            del level.locks[door]
            continue
        p = rng.choice(choices)
        free.remove(p)
        level.items[p] = Item('key', color)
    assert exit_pos in key_reachable(level)
    count = max(5, round((5 + number) * difficulty))
    for _ in range(count):
        kind = rng.choice(list(BASE))
        hp, dex, strength, agg = BASE[kind]
        scale = (1 + (number - 1) * 0.055) * difficulty
        hp = max(1, round(hp * scale))
        level.enemies.append(Enemy(kind, free.pop(), hp, hp, max(1, round(dex * scale)), max(1, round(strength * scale)), agg))
    useful = max(4, 14 - number // 2)
    if difficulty < 1:
        useful += 2
    for n in range(useful):
        kind = 'food' if n % 3 == 0 else rng.choice(['food', 'elixir', 'scroll', 'weapon'])
        if kind == 'food':
            item = Item(kind, 'ration', health=22 + number)
        elif kind == 'weapon':
            item = Item(kind, rng.choice(['dagger', 'sword', 'axe']), strength=4 + number // 3)
        else:
            attr = rng.choice(['strength', 'dexterity', 'maximum_health'])
            item = Item(kind, attr, **{attr: 10 if attr == 'maximum_health' else 3})
        level.items[free.pop()] = item
    return level

def bresenham(a, b):
    x, y = a
    tx, ty = b
    dx, dy = (abs(tx - x), -abs(ty - y))
    sx, sy = (1 if x < tx else -1, 1 if y < ty else -1)
    err = dx + dy
    points = []
    while True:
        points.append((x, y))
        if (x, y) == b:
            return points
        e = 2 * err
        if e >= dy:
            err += dy
            x += sx
        if e <= dx:
            err += dx
            y += sy

def visible(level, pos, keys=()):
    ri = level.room_at(pos)
    cells = set()
    if ri is not None:
        r = level.rooms[ri]
        cells = {p for p in level.tiles if r.contains(p)}
        level.visited_rooms.add(ri)
    for y in range(pos[1] - 7, pos[1] + 8):
        for x in range(pos[0] - 7, pos[0] + 8):
            if math.dist(pos, (x, y)) > 7:
                continue
            for p in bresenham(pos, (x, y)):
                if p not in level.tiles:
                    break
                cells.add(p)
                if level.tiles[p] == '|' or (p in level.locks and level.locks[p] not in keys):
                    break
    if ri is not None:
        cells = {p for p in cells if level.room_at(p) in (None, ri)}
    level.seen |= cells
    return cells

@dataclass
class Stats:
    treasure: int = 0
    level: int = 1
    kills: int = 0
    food: int = 0
    elixirs: int = 0
    scrolls: int = 0
    attacks: int = 0
    hits_taken: int = 0
    tiles: int = 0
    turns: int = 0

class Game:

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.seed = seed
        self.player = Character()
        self.player.backpack.put(Item('food', 'ration', health=25))
        self.player.backpack.put(Item('weapon', 'dagger', strength=4))
        self.stats = Stats()
        self.level = generate(1, self.rng)
        self.player.pos = self.level.start
        self.status = 'playing'
        self.messages = ['Найдите выход >. Пройдите все 21 этаж и выживите.']
        self.difficulty = 1.0
        self.floor_turns = 0
        self.low_health_turns = 0
        self.checkpoint = False
        self.run_id = f'{self.rng.getrandbits(128):032x}'

    def say(self, msg):
        self.messages = (self.messages + [msg])[-6:]

    def hit(self, a, d):
        return self.rng.random() < max(0.15, min(0.92, 0.65 + (a - d) * 0.025))

    def damage(self, strength, weapon=0):
        return max(1, round((strength + weapon) * self.rng.uniform(0.65, 1.15)))

    def step(self, dx, dy):
        if self.status != 'playing':
            return False
        if self.player.sleep:
            self.player.sleep -= 1
            self.say('Магический сон отнимает у вас один ход.')
            self.tick()
            return True
        target = add(self.player.pos, (dx, dy))
        enemy = next((e for e in self.level.enemies if e.pos == target), None)
        if enemy:
            self.attack(enemy)
        elif (dx, dy) == (0, 0):
            self.say('Вы ждёте и прислушиваетесь.')
        elif not self.level.walkable(target, self.player.keys):
            self.say('Заперто: найдите ' + name(self.level.locks[target]) + ' ключ.' if target in self.level.locks else 'Дорогу преграждает стена.')
            return False
        else:
            self.player.pos = target
            self.stats.tiles += 1
            if target in self.level.locks:
                self.say('Дверь открыта. Ключ: ' + name(self.level.locks.pop(target)) + '.')
            self.pickup()
            if target == self.level.exit:
                self.advance()
                return True
        self.tick()
        return True

    def pickup(self):
        item = self.level.items.get(self.player.pos)
        if item is None:
            return
        if item.type == 'key':
            self.player.keys.append(item.subtype)
            self.say('Найден ' + name(item.subtype) + ' ключ.')
        elif not self.player.backpack.put(item):
            self.say('Нет места: ' + name(item.type) + '. Предел — 9 предметов каждого типа.')
            return
        else:
            self.say('В рюкзак добавлено: ' + item_name(item.subtype, item.type) + '.')
        del self.level.items[self.player.pos]

    def attack(self, e):
        p = self.player
        self.stats.attacks += 1
        e.engaged = True
        e.invisible = False
        if e.type == 'v' and e.first:
            e.first = False
            self.say('Вампир уклоняется от вашей первой атаки!')
            return
        if not self.hit(p.dexterity, e.dexterity):
            self.say('Вы промахнулись.')
            return
        dmg = self.damage(p.strength, p.weapon.strength if p.weapon else 0)
        e.health -= dmg
        self.say(f'Вы наносите урон: {dmg}. Противник: {name(e.type).lower()}.')
        if e.health <= 0:
            reward = self.rng.randint(2, 8) + round((e.maximum_health + e.dexterity + e.strength + e.hostility) * (1 + self.level.number * 0.15))
            p.backpack.put(Item('treasure', 'gold', value=reward))
            self.stats.treasure += reward
            self.stats.kills += 1
            self.level.enemies.remove(e)
            self.say(f'Враг повержен. Золото: +{reward}.')

    def use(self, kind, index):
        if self.status != 'playing':
            return False
        p = self.player
        if p.sleep:
            return self.step(0, 0)
        if kind == 'weapon' and index == 0:
            if p.weapon is None:
                return False
            if not p.backpack.put(p.weapon):
                self.say('В рюкзаке нет свободного места для оружия.')
                return False
            p.weapon = None
            self.say('Оружие убрано в рюкзак. Руки пусты.')
        else:
            items = p.backpack.of_type(kind)
            if not 1 <= index <= len(items):
                return False
            item = items[index - 1]
            if kind == 'weapon' and p.weapon:
                occupied = {e.pos for e in self.level.enemies}
                spots = [add(p.pos, d) for d in DIRS if self.level.walkable(add(p.pos, d), p.keys) and add(p.pos, d) not in self.level.items and (add(p.pos, d) not in occupied) and (add(p.pos, d) != self.level.exit)]
                if not spots:
                    self.say('Рядом нет свободной клетки для старого оружия.')
                    return False
                self.level.items[spots[0]] = p.weapon
            p.backpack.items.remove(item)
            if kind == 'weapon':
                p.weapon = item
            elif kind == 'food':
                p.health = min(p.maximum_health, p.health + item.health)
                self.stats.food += 1
            elif kind in ('elixir', 'scroll'):
                for attr in ('maximum_health', 'dexterity', 'strength'):
                    value = getattr(item, attr)
                    setattr(p, attr, getattr(p, attr) + value)
                    if attr == 'maximum_health':
                        p.health += value
                    if value and kind == 'elixir':
                        p.effects.append([attr, value, 31])
                if kind == 'elixir':
                    self.stats.elixirs += 1
                else:
                    self.stats.scrolls += 1
            self.say('Использовано: ' + item_name(item.subtype, kind) + '.')
        self.tick()
        return True

    def path_step(self, start, target, occupied):
        q = deque([start])
        prev = {start: None}
        while q:
            at = q.popleft()
            if at == target:
                while prev[at] != start and prev[at] is not None:
                    at = prev[at]
                return at
            for d in DIRS:
                n = add(at, d)
                if n not in prev and n not in occupied and self.level.walkable(n):
                    prev[n] = at
                    q.append(n)
        return None

    def enemy_attack(self, e):
        p = self.player
        if e.counter or self.hit(e.dexterity, p.dexterity):
            dmg = self.damage(e.strength)
            p.health -= dmg
            self.stats.hits_taken += 1
            self.say(f'{name(e.type)} наносит вам урон: {dmg}.')
            if e.type == 'v':
                drain = min(2, p.maximum_health - 1)
                p.maximum_health -= drain
                p.health = min(p.health, p.maximum_health)
                self.say('Вампир снижает ваш максимум здоровья!')
            if e.type == 's' and self.rng.random() < 0.3:
                p.sleep = 1
                self.say('Змей-маг погружает вас в сон.')
        else:
            self.say(name(e.type) + ' промахивается.')
        if e.type == 'o':
            e.rest = 1
            e.counter = True

    def tick(self):
        self.stats.turns += 1
        self.floor_turns += 1
        p = self.player
        if p.health < p.maximum_health * 0.35:
            self.low_health_turns += 1
        self.expire_effects()
        for e in list(self.level.enemies):
            if p.health <= 0:
                break
            if e.rest:
                e.rest -= 1
                continue
            dist = abs(e.pos[0] - p.pos[0]) + abs(e.pos[1] - p.pos[1])
            if dist == 1:
                e.engaged = True
                e.invisible = False
                self.enemy_attack(e)
                continue
            occupied = {m.pos for m in self.level.enemies if m is not e}
            nxt = None
            if dist <= e.hostility or e.engaged:
                nxt = self.path_step(e.pos, p.pos, occupied)
                if nxt:
                    e.engaged = True
                    e.invisible = False
            if nxt and nxt != p.pos:
                e.pos = nxt
                continue
            ri = self.level.room_at(e.pos)
            candidates = []
            if e.type == 'g' and ri is not None and (not e.engaged):
                candidates = self.level.rooms[ri].cells()
                e.invisible = self.stats.turns % 4 < 2
            elif e.type == 's':
                diagonals = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
                e.direction = (e.direction + 1) % 4
                candidates = [add(e.pos, diagonals[(e.direction + i) % 4]) for i in range(4)]
            else:
                candidates = [add(e.pos, d) for d in DIRS]
                self.rng.shuffle(candidates)
            valid = [n for n in candidates if self.level.walkable(n) and n not in occupied and (n != p.pos) and (ri is None or self.level.room_at(n) == ri)]
            if valid:
                old = e.pos
                e.pos = self.rng.choice(valid) if e.type == 'g' else valid[0]
                if e.type == 'o':
                    second = add(e.pos, (e.pos[0] - old[0], e.pos[1] - old[1]))
                    if self.level.walkable(second) and second not in occupied and (second != p.pos) and (self.level.room_at(second) == ri):
                        e.pos = second
        if p.health <= 0:
            p.health = 0
            self.status = 'dead'
            self.say('Ваш поход окончен. Впереди — новое подземелье.')

    def expire_effects(self):
        p = self.player
        for effect in p.effects[:]:
            effect[2] -= 1
            if effect[2] <= 0:
                attr, value, _ = effect
                if attr == 'maximum_health':
                    value = min(value, p.maximum_health - 1)
                    p.health = max(1, p.health - value)
                setattr(p, attr, max(1, getattr(p, attr) - value))
                p.effects.remove(effect)
                self.say('Действие эликсира окончено: ' + name(attr) + '.')

    def advance(self):
        self.expire_effects()
        self.stats.turns += 1
        if self.level.number == 21:
            self.status = 'won'
            self.say('Вы выбрались из подземелья. Победа!')
            return
        ratio = self.low_health_turns / max(1, self.floor_turns)
        self.difficulty = 0.85 if ratio > 0.2 else 1.1 if self.player.health / self.player.maximum_health > 0.8 and self.floor_turns < 100 else 1.0
        self.stats.level += 1
        self.level = generate(self.stats.level, self.rng, self.difficulty)
        self.player.pos = self.level.start
        self.player.keys = []
        self.floor_turns = 0
        self.low_health_turns = 0
        self.checkpoint = True
        self.say(f'Этаж {self.level.number}. Подземелье становится мрачнее.')
