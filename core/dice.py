import re
import random

class DiceGroup:
    def __init__(self, num: int = 1, sides: int = 20):
        self.num = num
        self.sides = sides
        self.rolls = []
        self.keep_mode = None
        self.keep_count = None
        self.kept = []
        self.kept_indices = set()

    def parse(self, string: str):
        keep_match = re.search(r"k([hl])(\d+)$", string)
        if keep_match:
            self.keep_mode = keep_match.group(1)
            self.keep_count = int(keep_match.group(2))
            string = string[:keep_match.start()]

        if "d" in string:
            components = string.split("d")
            if len(components) != 2:
                raise ValueError("Invalid dice format.")
            prefix = components[0]
            suffix = components[1]

            if prefix == "":
                self.num = 1
            elif prefix.isdecimal():
                self.num = int(prefix)
            else:
                raise ValueError("Invalid dice count")

            if suffix == "":
                self.sides = 20
            elif suffix.isdecimal():
                self.sides = int(suffix)
            else:
                raise ValueError("Invalid side count")
            
        elif string.isdecimal():
            self.num = 1
            self.sides = int(string)
        else:
            raise ValueError("Invalid dice format.")

        if self.num > 100:
            raise ValueError("Please don't try to crash my computer :3")
        if self.keep_count is not None:
            if self.keep_count < 1:
                raise ValueError("Keep count must be at least 1")
            if self.keep_count > self.num:
                raise ValueError("Keep count cannot exceed the number of dice")

    def roll(self) -> int:
        self.rolls = []
        self.kept = []
        self.kept_indices = set()

        for _ in range(self.num):
            self.rolls.append(
                random.randint(1, self.sides)
            )

        self.rolls.sort(reverse=True)

        if self.keep_mode is None:
            self.kept_indices = set(range(len(self.rolls)))
        else:
            keep_count = self.keep_count or 1
            reverse = self.keep_mode == "h"
            self.kept_indices = set(
                sorted(
                    range(len(self.rolls)),
                    key=lambda index: self.rolls[index],
                    reverse=reverse,
                )[:keep_count]
            )

        self.kept = [
            roll for index, roll in enumerate(self.rolls)
            if index in self.kept_indices
        ]

        return sum(self.kept)