from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict
from uuid import uuid4

class FormBase(BaseModel):
    name: str
    description: Optional[str] = None
    status: Literal["draft", "published", "paused"] = "draft"
    mode: Literal["chat", "questionaire"]
    type: Literal["static", "dynamic"]

class FormCreate(FormBase):
    pass

class Form(FormBase):
    # Using default_factory ensures a new UUID for every form object creation
    id: str = Field(default_factory=lambda: str(uuid4()))
    owner_id: str

class QuestionBase(BaseModel):
    title: str
    field_type: Literal[
        "short_text",
        "long_text",
        "single_select",
        "multi_select",
        "dropdown",
        "file_upload"
    ]
    required: bool = False
    options: Optional[List[str]] = None  # for select fields

class QuestionCreate(QuestionBase):
    pass

class Question(QuestionBase):
    id: str = Field(default_factory=lambda: str(uuid4()))
    form_id: str

class Response(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    form_id: str
    answers: Dict[str, str]  # {question_id: answer}