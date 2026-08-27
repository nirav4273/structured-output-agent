from pydantic import BaseModel, Field, field_validator, model_validator


class LineItem(BaseModel):
    """A single line item on an invoice."""

    description: str = Field(description="What was purchased")
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)
    line_total: float = Field(gt=0)

    @field_validator("line_total")
    @classmethod
    def line_total_matches_math(cls, v: float, info) -> float:
        quantity = info.data.get("quantity")
        unit_price = info.data.get("unit_price")
        if quantity is not None and unit_price is not None:
            expected = round(quantity * unit_price, 2)
            if abs(v - expected) > 0.01:
                raise ValueError(
                    f"line_total={v} does not match quantity({quantity}) * unit_price({unit_price}) = {expected}"
                )
        return v


class Invoice(BaseModel):
    """A vendor invoice made up of one or more line items."""

    invoice_number: str
    vendor: str
    items: list[LineItem] = Field(min_length=1)
    subtotal: float = Field(gt=0)
    tax: float = Field(ge=0)
    total: float = Field(gt=0)

    @model_validator(mode="after")
    def totals_are_consistent(self) -> "Invoice":
        computed_subtotal = round(sum(item.line_total for item in self.items), 2)
        if abs(computed_subtotal - self.subtotal) > 0.01:
            raise ValueError(
                f"subtotal={self.subtotal} does not match sum of line items = {computed_subtotal}"
            )

        computed_total = round(self.subtotal + self.tax, 2)
        if abs(computed_total - self.total) > 0.01:
            raise ValueError(
                f"total={self.total} does not match subtotal({self.subtotal}) + tax({self.tax}) = {computed_total}"
            )
        return self
