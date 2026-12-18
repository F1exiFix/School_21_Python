from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
import json
import os
from .domain import Game, Character, Backpack, Item, Enemy, Room, Corridor, Level, Stats
SCHEMA = 1

def tuples(value):
    return tuple((tuples(x) for x in value)) if isinstance(value, list) else value

def snapshot(game):
    level = game.level
    return {'schema': SCHEMA, 'seed': game.seed, 'run_id': game.run_id, 'rng': game.rng.getstate(), 'player': asdict(game.player), 'stats': asdict(game.stats), 'status': game.status, 'messages': game.messages, 'difficulty': game.difficulty, 'floor_turns': game.floor_turns, 'low_health_turns': game.low_health_turns, 'level': {'number': level.number, 'rooms': [asdict(r) for r in level.rooms], 'corridors': [asdict(c) for c in level.corridors], 'tiles': [[*p, t] for p, t in level.tiles.items()], 'start': level.start, 'exit': level.exit, 'start_room': level.start_room, 'enemies': [asdict(e) for e in level.enemies], 'items': [[*p, asdict(i)] for p, i in level.items.items()], 'locks': [[*p, c] for p, c in level.locks.items()], 'seen': sorted(level.seen), 'visited_rooms': sorted(level.visited_rooms)}}

def restore(data):
    if data['schema'] != SCHEMA:
        raise ValueError('Неподдерживаемая версия сохранения')
    g = Game(data['seed'])
    p = dict(data['player'])
    p['pos'] = tuple(p['pos'])
    p['weapon'] = Item(**p['weapon']) if p['weapon'] else None
    p['backpack'] = Backpack([Item(**i) for i in p['backpack']['items']])
    g.player = Character(**p)
    d = data['level']
    g.level = Level(d['number'], [Room(**r) for r in d['rooms']], [Corridor(tuple(c['rooms']), [tuple(p) for p in c['cells']]) for c in d['corridors']], {(x, y): t for x, y, t in d['tiles']}, tuple(d['start']), tuple(d['exit']), d['start_room'], [Enemy(**dict(e, pos=tuple(e['pos']))) for e in d['enemies']], {(x, y): Item(**i) for x, y, i in d['items']}, {(x, y): c for x, y, c in d['locks']}, {tuple(p) for p in d['seen']}, set(d['visited_rooms']))
    g.stats = Stats(**data['stats'])
    for name in ('status', 'messages', 'difficulty', 'floor_turns', 'low_health_turns', 'run_id'):
        setattr(g, name, data[name])
    g.rng.setstate(tuples(data['rng']))
    if not 1 <= g.level.number <= 21 or g.stats.level != g.level.number:
        raise ValueError('Некорректный этаж')
    if not g.level.walkable(g.player.pos, g.player.keys):
        raise ValueError('Некорректная позиция')
    if not 1 <= g.player.maximum_health or not 0 <= g.player.health <= g.player.maximum_health:
        raise ValueError('Некорректное здоровье')
    return g

class Repository:

    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.save_path = self.directory / 'save.json'
        self.scores_path = self.directory / 'scores.json'

    def atomic(self, path, data):
        tmp = path.with_suffix('.tmp')
        with tmp.open('w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)

    def save(self, game):
        self.atomic(self.save_path, snapshot(game))

    def load(self):
        try:
            with self.save_path.open(encoding='utf-8') as f:
                return restore(json.load(f))
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as e:
            raise ValueError('Не удалось загрузить сохранение: ' + error_detail(e)) from e

    def scores(self):
        if not self.scores_path.exists():
            return []
        try:
            data = json.loads(self.scores_path.read_text(encoding='utf-8'))
            if not isinstance(data, list):
                raise ValueError('Ожидался список результатов')
            for row in data:
                Stats(**{k: row[k] for k in Stats.__dataclass_fields__})
            return sorted(data, key=lambda r: r['treasure'], reverse=True)
        except (OSError, ValueError, TypeError, KeyError) as e:
            raise ValueError('Не удалось прочитать рекорды: ' + error_detail(e)) from e

    def record(self, game, outcome=None):
        rows = [r for r in self.scores() if r['run_id'] != game.run_id]
        rows.append(dict(asdict(game.stats), run_id=game.run_id, outcome=outcome or game.status, date=datetime.now(timezone.utc).isoformat(timespec='seconds')))
        self.atomic(self.scores_path, sorted(rows, key=lambda r: r['treasure'], reverse=True))

    def clear_save(self):
        self.save_path.unlink(missing_ok=True)

def error_detail(error):
    if isinstance(error, FileNotFoundError):
        return 'файл не найден.'
    if isinstance(error, PermissionError):
        return 'нет доступа к файлу.'
    if isinstance(error, json.JSONDecodeError):
        return 'повреждён файл JSON.'
    if isinstance(error, OSError):
        return 'ошибка файловой системы.'
    if isinstance(error, (KeyError, TypeError, IndexError, AttributeError)):
        return 'некорректная структура данных.'
    return str(error)
