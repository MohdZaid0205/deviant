from abc import ABC, abstractmethod
from collections.abc import Generator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any, Union, overload, Optional


class InferenceRole(Enum):

    U = "U"  # User
    A = "A"  # Assistant
    T = "T"  # Tool
    S = "S"  # Memory


type con = float  # confidence score


@dataclass
class InferenceTextData:

    role: InferenceRole
    data: Union[str, list[str]]
    meta: Union[con, list[con]]


@dataclass
class InferenceImageData: ...


@dataclass
class InferenceVoiceData: ...


type InferenceData = InferenceTextData | InferenceImageData | InferenceVoiceData


@dataclass
class InferenceMessage:

    content: Optional[InferenceData | list[InferenceData]] = None
    time: datetime = field(default_factory=lambda: datetime.now(UTC))


class InferenceBase(ABC):

    @overload
    @abstractmethod
    def generate(
        self,
        prompt: InferenceMessage | list[InferenceMessage],
        systems: Optional[InferenceMessage | list[InferenceMessage]] = None,
        history: Optional[InferenceMessage | list[InferenceMessage]] = None,
        context: Optional[InferenceMessage | list[InferenceMessage]] = None,
    ) -> InferenceMessage:
        pass

    @overload
    @abstractmethod
    def generate(
        self,
        prompt: InferenceMessage | list[InferenceMessage],
        systems: Optional[InferenceMessage | list[InferenceMessage]] = None,
        history: Optional[InferenceMessage | list[InferenceMessage]] = None,
        context: Optional[InferenceMessage | list[InferenceMessage]] = None,
    ) -> Generator[str, None, None]:
        pass
