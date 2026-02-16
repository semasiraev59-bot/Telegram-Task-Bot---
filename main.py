from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
import json
import os
from datetime import datetime

API_TOKEN = 'ВАШ_API_KEY'  # вставь сюда токен своего бота
bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# Проверка наличия файла с задачами
if not os.path.exists("tasks.json"):
    with open("tasks.json", "w") as f:
        json.dump({}, f)

# Добавление задачи
@dp.message_handler(commands=['add'])
async def add_task(message: types.Message):
    # формат: /add Название задачи | 2026-02-16
    try:
        text = message.text[5:].split('|')
        task_name = text[0].strip()
        deadline = text[1].strip()
        user_id = str(message.from_user.id)

        with open("tasks.json", "r") as f:
            data = json.load(f)

        if user_id not in data:
            data[user_id] = []

        data[user_id].append({"task": task_name, "deadline": deadline, "done": False})

        with open("tasks.json", "w") as f:
            json.dump(data, f)

        await message.reply(f"Задача '{task_name}' добавлена с дедлайном {deadline}")
    except:
        await message.reply("Используй формат: /add Название задачи | Дата (YYYY-MM-DD)")

# Просмотр задач
@dp.message_handler(commands=['tasks'])
async def list_tasks(message: types.Message):
    user_id = str(message.from_user.id)
    with open("tasks.json", "r") as f:
        data = json.load(f)

    if user_id not in data or not data[user_id]:
        await message.reply("У тебя пока нет задач!")
        return

    response = "Твои задачи:\n"
    for i, t in enumerate(data[user_id], 1):
        status = "✅" if t["done"] else "❌"
        response += f"{i}. {t['task']} - {t['deadline']} {status}\n"
    await message.reply(response)

# Отметить задачу как выполненную
@dp.message_handler(commands=['done'])
async def mark_done(message: types.Message):
    # формат: /done 1
    try:
        index = int(message.text[6:]) - 1
        user_id = str(message.from_user.id)
        with open("tasks.json", "r") as f:
            data = json.load(f)

        if index < 0 or index >= len(data[user_id]):
            await message.reply("Неверный номер задачи")
            return

        data[user_id][index]["done"] = True

        with open("tasks.json", "w") as f:
            json.dump(data, f)

        await message.reply(f"Задача '{data[user_id][index]['task']}' отмечена как выполненная!")
    except:
        await message.reply("Используй формат: /done НОМЕР_ЗАДАЧИ")

# Статистика
@dp.message_handler(commands=['stats'])
async def stats(message: types.Message):
    user_id = str(message.from_user.id)
    with open("tasks.json", "r") as f:
        data = json.load(f)

    if user_id not in data or not data[user_id]:
        await message.reply("У тебя пока нет задач!")
        return

    total = len(data[user_id])
    done = sum(1 for t in data[user_id] if t["done"])
    await message.reply(f"Всего задач: {total}\nВыполнено: {done}\nОсталось: {total - done}")

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)