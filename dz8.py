
from aiogram import Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

router = Router()


# Состояние теста
class QuizState(StatesGroup):
    answering = State()


# Вопросы теста
questions = [
    {
        "question": "1. Какой тип данных хранит целые числа?",
        "options": ["str", "int", "float", "list"],
        "answer": 1
    },
    {
        "question": "2. Как вывести текст на экран?",
        "options": ["print()", "input()", "write()", "show()"],
        "answer": 0
    },
    {
        "question": "3. Какой оператор используется для возведения в степень?",
        "options": ["*", "//", "**", "%"],
        "answer": 2
    },
    {
        "question": "4. Как создать список?",
        "options": ["{}", "()", "[]", "<>"],
        "answer": 2
    },
    {
        "question": "5. Что возвращает функция len()?",
        "options": [
            "Тип объекта",
            "Длину объекта",
            "Последний элемент",
            "Сумму элементов"
        ],
        "answer": 1
    },
    {
        "question": "6. Как объявить функцию в Python?",
        "options": ["function", "def", "func", "create"],
        "answer": 1
    },
    {
        "question": "7. Какой цикл используется для перебора элементов?",
        "options": ["if", "while", "for", "def"],
        "answer": 2
    },
    {
        "question": "8. Как проверить равенство двух значений?",
        "options": ["=", "!=", "==", ">="],
        "answer": 2
    },
    {
        "question": "9. Какой тип данных хранит True и False?",
        "options": ["int", "str", "bool", "float"],
        "answer": 2
    },
    {
        "question": "10. Как импортировать модуль math?",
        "options": [
            "include math",
            "import math",
            "using math",
            "load math"
        ],
        "answer": 1
    }
]


# Создание клавиатуры
def get_question_keyboard(question_index):
    buttons = []

    for i, option in enumerate(questions[question_index]["options"]):
        buttons.append([
            InlineKeyboardButton(
                text=option,
                callback_data=f"answer_{question_index}_{i}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


# Отправка вопроса
async def send_question(message: Message, state: FSMContext):
    data = await state.get_data()
    question_index = data["question_index"]

    question = questions[question_index]

    await message.answer(
        question["question"],
        reply_markup=get_question_keyboard(question_index)
    )


# Начало теста
async def start_quiz(message: Message, state: FSMContext):
    await state.set_state(QuizState.answering)

    await state.update_data(
        question_index=0,
        correct_answers=0
    )

    await message.answer(
        "Привет! 👋\n"
        "Давай проверим твои знания Python!\n\n"
        "Тест состоит из 10 вопросов.\n"
        "Выбирай правильный вариант ответа."
    )

    await send_question(message, state)


# Команда /start
@router.message(Command("start"))
async def start_command(message: Message, state: FSMContext):
    await start_quiz(message, state)


# Проверка ответов
@router.callback_query(
    QuizState.answering,
    F.data.startswith("answer_")
)
async def check_answer(callback: CallbackQuery, state: FSMContext):

    data = await state.get_data()

    question_index = data.get("question_index", 0)
    correct_answers = data.get("correct_answers", 0)

    try:
        _, question_number, selected_answer = callback.data.split("_")

        question_number = int(question_number)
        selected_answer = int(selected_answer)

    except (ValueError, AttributeError):
        await callback.answer("Некорректный ответ!")
        return

    # Защита от старых кнопок
    if question_number != question_index:
        await callback.answer("Этот вопрос уже завершён!")
        return

    if question_index >= len(questions):
        await callback.answer("Тест уже завершён!")
        return

    question = questions[question_index]

    if selected_answer not in range(len(question["options"])):
        await callback.answer("Некорректный вариант!")
        return

    # Проверка правильного ответа
    if selected_answer == question["answer"]:
        correct_answers += 1
        await callback.answer("Правильно! ✅")
    else:
        await callback.answer("Неправильно! ❌")

    # Удаление старых кнопок
    await callback.message.edit_reply_markup(
        reply_markup=None
    )

    question_index += 1

    await state.update_data(
        question_index=question_index,
        correct_answers=correct_answers
    )

    # Проверка окончания теста
    if question_index >= len(questions):
        await finish_quiz(callback.message, state)
    else:
        await send_question(callback.message, state)


# Завершение теста
async def finish_quiz(message: Message, state: FSMContext):

    data = await state.get_data()

    correct_answers = data["correct_answers"]
    total_questions = len(questions)

    percentage = correct_answers / total_questions * 100

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔄 Начать заново",
                    callback_data="restart"
                )
            ]
        ]
    )

    await message.answer(
        "🏁 Тест завершён!\n\n"
        f"Правильных ответов: {correct_answers} из {total_questions}\n\n"
        f"Процент правильных ответов: {percentage:.0f}%\n\n"
        "Спасибо за прохождение теста! 🎉",
        reply_markup=keyboard
    )

    await state.clear()


# Повторное прохождение
@router.callback_query(F.data == "restart")
async def restart_quiz(callback: CallbackQuery, state: FSMContext):

    await callback.answer("Начинаем заново!")

    await start_quiz(callback.message, state)


# Отмена теста
@router.message(Command("cancel"))
async def cancel_quiz(message: Message, state: FSMContext):

    current_state = await state.get_state()

    if current_state is None:
        await message.answer("Сейчас тест не запущен.")
        return

    await state.clear()

    await message.answer(
        "❌ Тест отменён.\n"
        "Чтобы начать заново, отправь /start."
    )
