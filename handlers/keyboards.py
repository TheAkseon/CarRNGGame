from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

BTN_SPIN = "Крутить"
BTN_INVENTORY = "Инвентарь"


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_SPIN)],
            [KeyboardButton(text=BTN_INVENTORY)],
        ],
        resize_keyboard=True,
    )


def spin_result_keyboard(value: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Оставить", callback_data="spin:keep"),
                InlineKeyboardButton(
                    text=f"Продать за {value:,}".replace(",", " "),
                    callback_data="spin:sell",
                ),
            ]
        ]
    )