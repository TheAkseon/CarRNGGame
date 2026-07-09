from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from handlers.keyboards import BTN_INVENTORY
from storage.db import Database

router = Router()


def _format_inventory(db: Database, user_id: int) -> str:
    player = db.get_or_create_user(user_id)
    cars = db.get_inventory(user_id)

    if not cars:
        return (
            "Инвентарь пуст.\n"
            f"Баланс: {player.money:,}".replace(",", " ")
        )

    lines = [f"{index}. {car.display_line()}" for index, car in enumerate(cars, start=1)]
    lines.append("")
    lines.append(f"Машин: {len(cars)} / {player.garage_cap}")
    lines.append(f"Баланс: {player.money:,}".replace(",", " "))
    return "\n".join(lines)


@router.message(Command("inventory"))
@router.message(F.text == BTN_INVENTORY)
async def inventory_handler(message: Message, db: Database) -> None:
    text = _format_inventory(db, message.from_user.id)
    await message.answer(text)