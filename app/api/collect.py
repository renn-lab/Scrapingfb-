from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.db.session import get_db
from app.services.reels_collector import reels_collector
from app.db.models import Run
from pydantic import BaseModel
from typing import Optional, List, Any
import uuid

router = APIRouter()

class CollectRequest(BaseModel):
    keyword: str
    language: str = "en"
    country: str = "US"
    force_refresh: bool = False

class ReelResponse(BaseModel):
    source: str
    rank: int
    reel_url: str
    creator_name: Optional[str]
    caption: Optional[str]
    plays_raw: str
    plays_num: Optional[int]
    likes_raw: Optional[str]

class TemplateResponse(BaseModel):
    template_type: str
    template_text: str
    example_1: Optional[str]
    example_2: Optional[str]

class RunStatusResponse(BaseModel):
    job_id: uuid.UUID
    status: str
    keyword: str
    language: str
    country: str
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    reels: List[ReelResponse] = []
    templates: List[TemplateResponse] = []

@router.post("/collect/reels")
async def collect_reels(
    request: CollectRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    # Check cache
    if not request.force_refresh:
        cached_run = await reels_collector.get_cached_run(
            db, request.keyword, request.language, request.country
        )
        if cached_run:
            return {
                "job_id": cached_run.id,
                "status": "success",
                "cached": True
            }

    # Create new run
    run = await reels_collector.create_run(
        db, request.keyword, request.language, request.country
    )

    # Enqueue background task
    background_tasks.add_task(
        reels_collector.process_collection,
        run.id
    )

    return {
        "job_id": run.id,
        "status": "queued",
        "cached": False
    }

@router.get("/collect/status/{job_id}", response_model=RunStatusResponse)
async def get_status(job_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Run)
        .options(selectinload(Run.reels), selectinload(Run.templates))
        .where(Run.id == job_id)
    )
    run = result.scalars().first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Job not found")

    reels_data = [
        ReelResponse(
            source=r.source_type,
            rank=r.rank,
            reel_url=r.reel_url,
            creator_name=r.creator_name,
            caption=r.caption,
            plays_raw=r.plays_raw,
            plays_num=r.plays_num,
            likes_raw=r.likes_raw
        ) for r in run.reels
    ]
    
    templates_data = [
        TemplateResponse(
            template_type=t.template_type,
            template_text=t.template_text,
            example_1=t.example_1,
            example_2=t.example_2
        ) for t in run.templates
    ]

    return RunStatusResponse(
        job_id=run.id,
        status=run.status,
        keyword=run.keyword,
        language=run.language,
        country=run.country,
        error_code=run.error_code,
        error_message=run.error_message,
        reels=reels_data,
        templates=templates_data
    )
