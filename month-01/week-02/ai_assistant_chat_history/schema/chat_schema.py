from pydantic import BaseModel, Field
from typing import Optional, Literal

class ChatMessage(BaseModel):
  role: Literal["user", "assistant"]
  contant:str

class ChatRequest(BaseModel):
  conversation_id: Optional[str] = None
  message:str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
  conversation_id:str
  response:str
  input_token:int
  output_token:int
  request_id:str

class ChatHistoryResponse(BaseModel):
  conversation_id:str
  message:list[ChatMessage]
  total_message:int

class DeleteConversationResponse(BaseModel):
  conversation_id:str
  message:str