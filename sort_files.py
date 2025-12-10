import argparse
import asyncio
import logging
from pathlib import Path
import aiofiles  # Потрібно встановити: pip install aiofiles
import os

# Налаштування логування
logging.basicConfig(
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)

async def copy_file(file_path: Path, output_folder: Path):
    """
    Асинхронно копіює файл у відповідну підпапку на основі розширення.
    """
    try:
        # Отримуємо розширення файлу (без крапки)
        extension = file_path.suffix[1:]
        
        # Якщо розширення немає, кладемо в папку 'others'
        if not extension:
            extension = 'others'
        
        # Формуємо шлях до цільової папки
        target_folder = output_folder / extension
        
        # Створення папки (синхронна операція, але швидка; 
        # для повної асинхронності можна винести в executor, але тут це спрощено)
        try:
            target_folder.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            logging.error(f"Не вдалося створити папку {target_folder}: {e}")
            return

        target_file = target_folder / file_path.name

        # Асинхронне читання та запис файлу
        async with aiofiles.open(file_path, 'rb') as source:
            content = await source.read()
            async with aiofiles.open(target_file, 'wb') as dest:
                await dest.write(content)
        
        # print(f"Скопійовано: {file_path.name} -> {extension}") # Розкоментуйте для дебагу

    except Exception as e:
        logging.error(f"Помилка при копіюванні файлу {file_path}: {e}")

async def read_folder(source_folder: Path, output_folder: Path):
    """
    Рекурсивно читає файли та запускає задачі копіювання.
    """
    tasks = []
    
    try:
        # rglob('*') рекурсивно проходить по всіх файлах і папках
        for item in source_folder.rglob('*'):
            if item.is_file():
                # Створюємо асинхронну задачу для кожного файлу
                task = asyncio.create_task(copy_file(item, output_folder))
                tasks.append(task)
        
        # Чекаємо виконання всіх задач копіювання
        if tasks:
            await asyncio.gather(*tasks)
            
    except Exception as e:
        logging.error(f"Помилка при читанні папки {source_folder}: {e}")

async def main():
    # Обробка аргументів командного рядка
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширенням.")
    parser.add_argument("source", type=str, help="Шлях до вихідної папки")
    parser.add_argument("output", type=str, help="Шлях до папки призначення")
    
    args = parser.parse_args()
    
    source_path = Path(args.source)
    output_path = Path(args.output)
    
    # Перевірка існування вихідної папки
    if not source_path.exists() or not source_path.is_dir():
        logging.error(f"Вихідна папка не знайдена або це не директорія: {source_path}")
        return

    print(f"Початок сортування з {source_path} у {output_path}...")
    
    await read_folder(source_path, output_path)
    
    print("Сортування завершено.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nРоботу примусово зупинено користувачем.")