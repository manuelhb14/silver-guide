import os

from openai import APIError, AsyncOpenAI

from database.models import Creator


class OutreachAIConfigError(RuntimeError):
    """Raised when the OpenAI API is not configured (e.g. missing API key)."""


async def generate_dm(creator: Creator, product_name: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise OutreachAIConfigError(
            "OPENAI_API_KEY is not set. Add it to your environment or .env file."
        )

    client = AsyncOpenAI(api_key=api_key)
    system = (
        "You write short, friendly TikTok Shop outreach DMs for brands. "
        "Be specific to the creator's niche and audience size. "
        "Keep the message under 280 characters unless they need a bit more for clarity. "
        "No hashtags unless one fits naturally. Sound human, not salesy."
    )
    user = (
        f"Creator @{creator.username} in the {creator.niche} niche "
        f"with about {creator.follower_count} followers.\n"
        f"Product to pitch: {product_name}.\n"
        "Write one personalized DM inviting them to collaborate or try the product on TikTok Shop."
    )

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.7,
        )
    except APIError as e:
        raise RuntimeError("The language model service returned an error.") from e

    choice = response.choices[0].message.content
    if not choice:
        raise RuntimeError("The language model returned an empty message.")
    return choice.strip()
