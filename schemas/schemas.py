from pydantic import BaseModel, ConfigDict, Field


class CreatorCreate(BaseModel):
    username: str
    niche: str
    follower_count: int = Field(..., ge=0)


class CreatorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    niche: str
    follower_count: int


class OutreachGenerateRequest(BaseModel):
    product_name: str


class OutreachMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    creator_id: int
    product_name: str
    generated_script: str
    status: str
