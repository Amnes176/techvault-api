from typing import Optional
import re
from sqlmodel import SQLModel, Field
from pydantic import EmailStr, field_validator

class Supplier(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True, min_length=2, max_length=100)
    contact_person: str = Field(min_length=2, max_length=100)
    email: EmailStr = Field(unique=True, index=True)
    phone: str
    is_active: bool = True
    
class SupplierCreate(SQLModel):
	name: str = Field(min_length=2, max_length=100)
	contact_person: str = Field(min_length=2, max_length=100)
	email: EmailStr
	phone: str
	is_active: bool = True
    
	@field_validator("phone")
	def validate_phone(cls, value):
		pattern = r"^(\+254|0)[17]\d{8}$"
		if not re.match(pattern, value):
			raise ValueError("Phone number must be a valid Kenyan phone number.")
		return value
		
class SupplierUpdate(SQLModel):
	name: Optional[str] = None
	contact_person: Optional[str] = None
	email: Optional[EmailStr] = None
	phone: Optional[str] = None
	is_active: Optional[bool] = None
	
	@field_validator("phone")
	def validate_phone(cls, value):
		if value is None:
			return value
		pattern = r"^(\+254|0)[17]\d{8}$"
		if not re.match(pattern, value):
			raise ValueError("Phone number must be a valid Kenyan phone number.")
		return value
