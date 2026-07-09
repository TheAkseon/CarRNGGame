from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from game.engine import SpinEngine
from handlers.keyboards import BTN_SPIN, spin_result_keyboard
from storage.db import Database

router = Router()
engine = SpinEngine()


def _format_win(car) -> str:
    return (
        f"Вы выиграли: {car.name}\n"
        f"Редкость: {car.rarity}\n"
        f"Стоимость: {car.value:,}".replace(",", " ")
        + "\n\nЧто сделать с машиной?"
    )


async def _handle_spin(message: Message, db: Database) -> None:
    user_id = message.from_user.id
    player = db.get_or_create_user(user_id)

    if db.get_pending_car(user_id) is not None:
        await message.answer(
            "Сначала решите судьбу предыдущей машины: оставьте или продайте её."
        )
        return

    car = engine.spin(player.chance_mult)
    if car is None:
        await message.answer("Ничего не выпало. Попробуйте снова!")
        return

    db.set_pending_car(user_id, car)
    await message.answer(
        _format_win(car),
        reply_markup=spin_result_keyboard(car.value),
    )


@router.message(Command("spin"))
@router.message(F.text == BTN_SPIN)
async def spin_handler(message: Message, db: Database) -> None:
    await _handle_spin(message, db)


@router.callback_query(F.data == "spin:keep")
async def keep_car(callback: CallbackQuery, db: Database) -> None:
    user_id = callback.from_user.id
    player = db.get_or_create_user(user_id)
    car = db.get_pending_car(user_id)

    if car is None:
        await callback.answer("Нет машины для сохранения.", show_alert=True)
        return

    if db.count_inventory(user_id) >= player.garage_cap:
        await callback.answer(
            f"Инвентарь полон ({player.garage_cap} мест). Продайте машину.",
            show_alert=True,
        )
        return

    db.add_to_inventory(user_id, car)
    db.clear_pending_car(user_id)
    await callback.answer("Добавлено в инвентарь!")
    await callback.message.edit_text(
        f"{car.name} добавлена в инвентарь.\n"
        f"Машин: {db.count_inventory(user_id)} / {player.garage_cap}"
    )


@router.callback_query(F.data == "spin:sell")
async def sell_car(callback: CallbackQuery, db: Database) -> None:
    user_id = callback.from_user.id
    car = db.get_pending_car(user_id)

    if car is None:
        await callback.answer("Нет машины для продажи.", show_alert=True)
        return

    balance = db.add_money(user_id, car.value)
    db.clear_pending_car(user_id)
    await callback.answer("Продано!")
    await callback.message.edit_text(
        f"{car.name} продана за {car.value:,}.\nБаланс: {balance:,}".replace(",", " ")
    )