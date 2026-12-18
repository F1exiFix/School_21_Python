import asyncio
import urllib.request
import os
from pathlib import Path

def _download_sync(url, save_dir):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            data = r.read()

        name = os.path.basename(url.split("?")[0]) or "image"
        path = Path(save_dir) / name
        i = 1
        while path.exists():
            path = Path(save_dir) / f"{Path(name).stem}_{i}{Path(name).suffix}"
            i += 1

        path.write_bytes(data)
        return "Успех"
    except Exception:
        return "Ошибка"

async def download(url, save_dir, idx, results):
    """Асинхронная обёртка: запускает синхронную загрузку в пуле потоков."""
    loop = asyncio.get_running_loop()
    results[idx] = await loop.run_in_executor(None, _download_sync, url, save_dir)

def ask_path():
    """Просит путь, пока он не окажется доступным для записи."""
    while True:
        try:
            path = input("Введите путь для сохранения: ").strip()
        except EOFError:
            print("Поток ввода закрыт. Завершение.")
            raise SystemExit(0)
        try:
            Path(path).mkdir(parents=True, exist_ok=True)
            test = Path(path) / ".t"
            test.touch()
            test.unlink()
            return path
        except Exception:
            print("Некорректный путь, попробуйте снова.")

def show(urls, results):
    """Печатает сводку в виде таблицы, сохраняя порядок ввода."""
    rows = [(u, results[i]) for i, u in enumerate(urls)]

    w1 = max([len("Ссылка")] + [len(u) for u, _ in rows])
    w2 = max([len("Статус")] + [len(s) for _, s in rows])

    sep = f"+{'-'*(w1+2)}+{'-'*(w2+2)}+"

    print("\nСводка об успешных и неуспешных загрузках\n")
    print(sep)
    print(f"| {'Ссылка':<{w1}} | {'Статус':<{w2}} |")
    print(sep)
    for url, status in rows:
        print(f"| {url:<{w1}} | {status:<{w2}} |")
    print(sep)


async def main():
    save_dir = ask_path()
    urls = []
    results = {}

    while True:
        try:
            url = input("Ссылка (пусто — конец): ").strip()
        except EOFError:
            break
        if not url:
            break
        urls.append(url)

    tasks = [
        asyncio.create_task(download(u, save_dir, i, results))
        for i, u in enumerate(urls)
    ]

    if tasks and not all(t.done() for t in tasks):
        print("Не все изображения загружены. Ожидаем...")

    await asyncio.gather(*tasks)

    show(urls, results)

if __name__ == "__main__":
    try:
        # Для Python 3.7+
        asyncio.run(main())
    except AttributeError:
        # Для Python 3.5 и 3.6
        loop = asyncio.get_event_loop()
        try:
            loop.run_until_complete(main())
        finally:
            loop.close()