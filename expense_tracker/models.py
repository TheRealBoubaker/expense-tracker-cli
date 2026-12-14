from dataclasses import dataclass, field, asdict  # tools to write classes faster
from datetime import date                          # to work with dates
from enum import Enum                              # for a fixed list of choices
import uuid                                        # to generate unique IDs


# Enum = a FIXED list of allowed values. No typos possible ("fod" instead of "food")
class Category(str, Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    BILLS = "bills"
    SHOPPING = "shopping"
    HEALTH = "health"
    FUN = "fun"
    OTHER = "other"


# @dataclass = writes __init__ and __str__ for you automatically
@dataclass
class Expense:
    amount: float                          # how much was spent
    category: Category                     # one of the Category values
    description: str = ""                  # optional note (default: empty)
    date: str = field(default_factory=lambda: date.today().isoformat())
    # ↑ default = today's date as text, e.g. "2026-12-14"
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    # ↑ default = a random 8-character ID, e.g. "a3f9c21b"

    # __post_init__ runs right after __init__: a perfect place to validate data
    def __post_init__(self):
        if self.amount <= 0:
            raise ValueError("Amount must be positive")
        self.category = Category(self.category)   # turns "food" into Category.FOOD
                                                  # (raises an error if invalid)

    def to_dict(self) -> dict:
        """Convert the expense to a dictionary (needed to save it as JSON)."""
        d = asdict(self)                     # dataclass -> dict
        d["category"] = self.category.value  # Category.FOOD -> "food"
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "Expense":
        """Create an Expense from a dictionary (used when loading from JSON)."""
        return cls(**data)                   # **data unpacks the dict into arguments