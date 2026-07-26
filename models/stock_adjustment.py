from sqlmodel import SQLModel, Field

class StockAdjustment(SQLModel):
    product_id: int
    quantity_to_add: int = Field(gt=0, description="Quantity to add to current stock.")
