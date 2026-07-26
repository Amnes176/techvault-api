from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional, List
from pydantic import field_validator, ValidationInfo, model_validator
import re

class Product(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	name: str = Field(index=True)
	description: str
	brand: str = Field(index=True)
	category: str = Field(index=True)
	price: float = Field(gt=0)
	stock: int = Field(ge=0)
	warranty_months: int = Field(ge=0)
	sku: str = Field(unique=True, index=True)
	supplier_id: Optional[int] = Field(default=None, foreign_key="supplier.id")
	created_at: datetime = Field(default_factory=datetime.utcnow)
	updated_at: datetime = Field(default_factory=datetime.utcnow)

class ProductCreate(SQLModel):
	name: str = Field(min_length=2, max_length=100)
	description: str = Field(min_length=10, max_length=500)
	brand: str
	category: str
	price: float
	stock: int = Field(ge=0)
	warranty_months: int
	sku: str
	supplier_id: Optional[int] = None
	 	
	@field_validator("name")
	def validate_name(cls, v):
		if not v[0].isupper():
			raise ValueError("Name must start with a capital letter")
		if re.search(r'[^a-zA-Z0-9\s]', v):
			raise ValueError("Name cannot contain special characters")
		if len(v.split()) < 1:
			raise ValueError("Name must contain at least one word")
		return v
		   	
	@field_validator("brand")
	def validate_brand(cls, v):
		ALLOWED_BRANDS = {"HP": "HP", "DELL": "Dell", "LENOVO": "Lenovo", "APPLE": "Apple", "SAMSUNG": "Samsung", "INTEL": "Intel", "AMD": "AMD", "CORSAIR": "Corsair", "LOGITECH": "Logitech", "OTHER": "Other"}
		brand = v.upper()
		if brand not in ALLOWED_BRANDS:
			raise ValueError("Invalid brand")
		return ALLOWED_BRANDS[brand]
			
	@field_validator("category")
	def validate_category(cls, v):
		ALLOWED_CATEGORIES = ["Laptops", "Monitors", "Storage", "Processors", "Memory", "Keyboards", "Mice", "Accessories" ]
		for category in ALLOWED_CATEGORIES:
			if category.lower() == v.lower():
				return category
		raise ValueError("Invalid product category")
	
	@field_validator("price")
	def validate_price(cls, v):
		if round(v, 2) != v:
		    raise ValueError("Price cannot have more than two decimal places")
		if v < 100:
		    raise ValueError("Minimum price is KSh 100")
		if v > 500000:
		    raise ValueError("Maximum price is KSh 500,000")
		return round(v, 2)
		
	@field_validator("sku")
	def validate_sku(cls, v):
		pattern = r"^[A-Z]{3,4}-[A-Z]{2,4}-[0-9]{4}$"
		if not re.match(pattern, v):
		    raise ValueError("Invalid SKU format")
		valid_prefixes = ["LAP", "MON", "STO", "PRO", "MEM", "KEY", "MOU", "ACC"]
		prefix = v.split("-")[0]
		if prefix not in valid_prefixes:
		    raise ValueError("Invalid category abbreviation")
		return v
		
	@model_validator(mode="after")
	def validate_warranty(self):  
		if self.warranty_months < 0 or self.warranty_months > 36:
			raise ValueError("Warranty must be between 0 and 36 months")
		if self.price > 50000 and self.warranty_months < 12:
			raise ValueError("Products over KSh 50,000 require at least 12 months warranty")
		return self

class ProductUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    warranty_months: Optional[int] = None
    sku: Optional[str] = None
    supplier_id: Optional[int] = None
