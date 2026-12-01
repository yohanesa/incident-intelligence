
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


LogLevel = Literal["INFO", "WARNING", "ERROR"]


class LogEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timestamp: datetime
    level: LogLevel

    service: str
    environment: str
    host: str

    method: str
    endpoint: str

    status_code: int | None
    duration_ms: int = Field(ge=0)

    message: str

    request_id: UUID
    correlation_id: UUID
