from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
    )

    session_id: str | None = None

    transaction_id: int | None = None


class ChatResponse(BaseModel):
    response: str

    session_id: str

    tokens_used: int

    response_time_ms: int

    is_flagged: bool = False

    model_config = ConfigDict(
        from_attributes=True,
    )
