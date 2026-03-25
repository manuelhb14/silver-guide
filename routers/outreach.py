import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Creator, OutreachMessage
from schemas.schemas import OutreachGenerateRequest, OutreachMessageResponse
from services.outreach_ai import OutreachAIConfigError, generate_dm

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/generate/{creator_id}",
    response_model=OutreachMessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def generate_outreach(
    creator_id: int,
    body: OutreachGenerateRequest,
    db: Annotated[Session, Depends(get_db)],
):
    creator = db.get(Creator, creator_id)
    if creator is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Creator not found.",
        )

    try:
        script = await generate_dm(creator, body.product_name)
    except OutreachAIConfigError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e),
        ) from e
    except RuntimeError as e:
        logger.warning("Outreach generation failed: %s", e)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to generate message from the language model.",
        ) from e

    message = OutreachMessage(
        creator_id=creator_id,
        product_name=body.product_name,
        generated_script=script,
        status="generated",
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
