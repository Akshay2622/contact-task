from pydantic import BaseModel

class ContactSchema(BaseModel):
    id: int
    resource_name: str
    name: str | None
    email: str | None
    phone: str | None

    class Config:
        orm_mode = True
