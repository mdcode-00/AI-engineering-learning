import asyncio
from openai import AsyncOpenAI

from app.services.config import GROQ_API

async def main():

    client = AsyncOpenAI(
        api_key=GROQ_API,
        base_url="https://api.groq.com/openai/v1"
    )

    models = await client.models.list()

    for model in models.data:
        print(model.id)

    await client.close()


asyncio.run(main())