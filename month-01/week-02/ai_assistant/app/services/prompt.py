from app.services.config import SYSTEM_PROMPT


def get_system_prompt() -> str:
  """Returns the configurable system prompt."""
  return SYSTEM_PROMPT