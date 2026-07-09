import random

from game.cars_data import get_all_cars
from game.models import Car


class SpinEngine:
    EXCLUSIVE_POOL_SIZE = 9

    def __init__(self) -> None:
        self.cars = get_all_cars()
        self.max_normal_index = len(self.cars) - self.EXCLUSIVE_POOL_SIZE - 1

    def spin(self, chance_mult: float = 1.0) -> Car | None:
        carnum = random.randint(0, self.max_normal_index)
        car = self.cars[carnum]
        win_threshold = car.base_chance * 100_000 * chance_mult
        roll = random.randint(0, 10_000_000)
        if roll <= win_threshold:
            return car
        return None