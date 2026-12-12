 import asyncio
import os
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

router = Router()


# --- Задача 1: Сложение двух чисел через FSM ---
class SumStates(StatesGroup):
    first_number = State()
    second_number = State()


@router.message(Command("sum"))
async def cmd_sum(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(SumStates.first_number)
    await message.answer("Введи первое число:")


@router.message(SumStates.first_number)
async def process_first_number(message: Message, state: FSMContext) -> None:
    try:
        num1 = float(message.text.strip().replace(",", "."))
    except (ValueError, AttributeError):
        await message.answer("Нужно ввести корректное число. Попробуй ещё раз:")
        return

    await state.update_data(first_number=num1)
    await state.set_state(SumStates.second_number)
    await message.answer("Введи второе число:")


@router.message(SumStates.second_number)
async def process_second_number(message: Message, state: FSMContext) -> None:
    try:
        num2 = float(message.text.strip().replace(",", "."))
    except (ValueError, AttributeError):
        await message.answer("Нужно ввести корректное число. Попробуй ещё раз:")
        return

    data = await state.get_data()
    num1 = data["first_number"]
    total = num1 + num2

    # Форматируем без лишнего ".0", если оба числа целые
    fmt = lambda x: int(x) if x.is_integer() else x
    await message.answer(f"Результат сложения: {fmt(num1)} + {fmt(num2)} = {fmt(total)}")
    await state.clear()


# --- Задача 2: Регистрация и валидация данных через FSM ---
class RegistrationStates(StatesGroup):
    name = State()
    age = State()
    password = State()


@router.message(Command("register"))
async def cmd_register(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(RegistrationStates.name)
    await message.answer("Введи имя (ровно 4 буквы):")


@router.message(RegistrationStates.name)
async def process_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if len(name) != 4 or not name.isalpha():
        await message.answer(
            "Ошибка: имя должно состоять ровно из 4 букв (без цифр и пробелов). Попробуй ещё раз:"
        )
        return

    await state.update_data(name=name)
    await state.set_state(RegistrationStates.age)
    await message.answer("Имя принято! Теперь введи возраст (не меньше 18):")


@router.message(RegistrationStates.age)
async def process_age(message: Message, state: FSMContext) -> None:
    raw_age = (message.text or "").strip()
    if not raw_age.isdigit():
        await message.answer("Ошибка: возраст должен быть целым числом. Попробуй ещё раз:")
        return

    age = int(raw_age)
    if age < 18:
        await message.answer("Ошибка: возраст должен быть не меньше 18. Попробуй ещё раз:")
        return

    await state.update_data(age=age)
    await state.set_state(RegistrationStates.password)
    await message.answer("Возраст принят! Теперь введи пароль (не короче 8 символов):")


@router.message(RegistrationStates.password)
async def process_password(message: Message, state: FSMContext) -> None:
    password = message.text or ""
    if len(password) < 8:
        await message.answer("Ошибка: пароль должен быть не короче 8 символов. Попробуй ещё раз:")
        return

    data = await state.get_data()
    await state.clear()
    await message.answer(
        "Данные успешно проверены и сохранены!\n"
        f"Имя: {data['name']}\n"
        f"Возраст: {data['age']}\n"
        f"Пароль: {'*' * len(password)}"
    )


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет! Доступные команды:\n"
        "/sum — сложить два числа по очереди\n"
        "/register — проверить имя, возраст и пароль"
    )


@router.message(F.text)
async def fallback_text(message: Message) -> None:
    await message.answer("Используй /sum или /register, чтобы начать.")


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "ВАШ_ТОКЕН_БОТА")
    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())