from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Extra = Literal["ac_inspection", "brake_inspection", "wheel_alignment"]


class EstimateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_to_lower=True)
    model: str = Field(min_length=1, max_length=50, examples=["Creta"])
    fuel: str = Field(min_length=1, max_length=30, examples=["petrol"])
    package: Literal["basic", "standard"]
    extras: list[Extra] = Field(default_factory=list, max_length=10)


class Estimate(BaseModel):
    demo: Literal[True] = True
    currency: Literal["INR"] = "INR"
    tax_included: Literal[True] = True
    category: str
    items: dict[str, int]
    total_inr: int
    note: str = "Estimate only. Extra oil, special grades, parts and repairs require approval."


CATEGORIES = {
    "swift": "hatchback", "i20": "hatchback",
    "city": "sedan", "dzire": "sedan",
    "creta": "suv", "nexon": "suv",
}
PRICES = {
    "basic": {"hatchback": 2499, "sedan": 2999, "suv": 3499},
    "standard": {"hatchback": 3999, "sedan": 4499, "suv": 4999},
}
FEES = {"ac_inspection": 499, "brake_inspection": 399, "wheel_alignment": 799}


def calculate(query: EstimateRequest) -> Estimate | None:
    category = CATEGORIES.get(query.model)
    if not category or query.fuel not in ("petrol", "diesel"):
        return None
    items = {query.package: PRICES[query.package][category]}
    for extra in dict.fromkeys(query.extras):
        included = extra == "brake_inspection" and query.package == "standard"
        items[extra] = 0 if included else FEES[extra]
    return Estimate(category=category, items=items, total_inr=sum(items.values()))
