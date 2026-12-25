from service.config import SYSTEM_PROMPT

def get_system_prompt() -> str:
  """Return the configurable system prompt."""
  return SYSTEM_PROMPT