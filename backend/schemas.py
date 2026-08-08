from typing import Annotated, Sequence
from typing_extensions import TypedDict

from langchain_core.messages import BaseMessage

from langgraph.graph.message import add_messages

from pydantic import BaseModel, Field


class MessageState(TypedDict):
    # The add_messages function defines how an update should be processed
    # Default is to replace. add_messages says "append"
    messages: Annotated[list[BaseMessage], add_messages]
    questions: Annotated[list[BaseMessage], add_messages]


class CraftResponse(BaseModel):
        """Craft response."""

        answer: str = Field(description="The final declarative response or statement based strictly on the provided inputs. Must contain only answers, facts, or conclusions.")
        question: str = Field(description="A separate, standalone question designed to gather missing information. Leave empty if no more information is needed.")


class BreakdownResponse(BaseModel):
        """Break the work."""

        epics: str = Field(description="A high-level strategic initiative or large body of work that can be broken down into stories.")
        stories: str = Field(description="A user-centric requirement or feature description written from the perspective of an end user.")
        tasks: str = Field(description="A small, concrete technical action or single piece of work required to complete a story.")