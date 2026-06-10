from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_post_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.PostReactions)

    post_reactions_all = query.all()
    post_reactions_all = (
        [new_data.to_dict() for new_data in post_reactions_all]
        if post_reactions_all
        else post_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_reactions_all": post_reactions_all},
    }
    return res


async def get_post_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostReactions)
    query = query.filter(and_(models.PostReactions.id == id))

    post_reactions_one = query.first()

    post_reactions_one = (
        (
            post_reactions_one.to_dict()
            if hasattr(post_reactions_one, "to_dict")
            else vars(post_reactions_one)
        )
        if post_reactions_one
        else post_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_reactions_one": post_reactions_one},
    }
    return res


async def post_post_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostReactions,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "reaction_type": reaction_type,
    }
    new_post_reactions = models.PostReactions(**record_to_be_added)
    db.add(new_post_reactions)
    db.commit()
    db.refresh(new_post_reactions)
    post_reactions_inserted_record = new_post_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_reactions_inserted_record": post_reactions_inserted_record},
    }
    return res


async def put_post_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostReactionsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostReactions)
    query = query.filter(and_(models.PostReactions.id == id))
    post_reactions_edited_record = query.first()

    if post_reactions_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "reaction_type": reaction_type,
        }.items():
            setattr(post_reactions_edited_record, key, value)

        db.commit()

        db.refresh(post_reactions_edited_record)

        post_reactions_edited_record = (
            post_reactions_edited_record.to_dict()
            if hasattr(post_reactions_edited_record, "to_dict")
            else vars(post_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_reactions_edited_record": post_reactions_edited_record},
    }
    return res


async def delete_post_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostReactions)
    query = query.filter(and_(models.PostReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_reactions_deleted = record_to_delete.to_dict()
    else:
        post_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_reactions_deleted": post_reactions_deleted},
    }
    return res


async def get_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.Follows)

    follows_all = query.all()
    follows_all = (
        [new_data.to_dict() for new_data in follows_all] if follows_all else follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_all": follows_all},
    }
    return res


async def get_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))

    follows_one = query.first()

    follows_one = (
        (
            follows_one.to_dict()
            if hasattr(follows_one, "to_dict")
            else vars(follows_one)
        )
        if follows_one
        else follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_one": follows_one},
    }
    return res


async def post_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostFollows,
):
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "follower_id": follower_id,
        "following_id": following_id,
        "created_at_dt": created_at_dt,
    }
    new_follows = models.Follows(**record_to_be_added)
    db.add(new_follows)
    db.commit()
    db.refresh(new_follows)
    follows_inserted_record = new_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_inserted_record": follows_inserted_record},
    }
    return res


async def put_follows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFollowsId,
):
    id: str = raw_data.id
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))
    follows_edited_record = query.first()

    if follows_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "follower_id": follower_id,
            "following_id": following_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(follows_edited_record, key, value)

        db.commit()

        db.refresh(follows_edited_record)

        follows_edited_record = (
            follows_edited_record.to_dict()
            if hasattr(follows_edited_record, "to_dict")
            else vars(follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_edited_record": follows_edited_record},
    }
    return res


async def get_post_hashtags(
    request: Request,
    db: Session,
):

    query = db.query(models.PostHashtags)

    post_hashtags_all = query.all()
    post_hashtags_all = (
        [new_data.to_dict() for new_data in post_hashtags_all]
        if post_hashtags_all
        else post_hashtags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_all": post_hashtags_all},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    conversation_id: Union[int, float] = raw_data.conversation_id
    sender_id: Union[int, float] = raw_data.sender_id
    body: str = raw_data.body
    media_url: str = raw_data.media_url
    shared_post_id: Union[int, float] = raw_data.shared_post_id
    is_disappearing: Union[int, float] = raw_data.is_disappearing
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "media_url": media_url,
        "sender_id": sender_id,
        "is_deleted": is_deleted,
        "created_at_dt": created_at_dt,
        "shared_post_id": shared_post_id,
        "conversation_id": conversation_id,
        "is_disappearing": is_disappearing,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    conversation_id: Union[int, float] = raw_data.conversation_id
    sender_id: Union[int, float] = raw_data.sender_id
    body: str = raw_data.body
    media_url: str = raw_data.media_url
    shared_post_id: Union[int, float] = raw_data.shared_post_id
    is_disappearing: Union[int, float] = raw_data.is_disappearing
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "media_url": media_url,
            "sender_id": sender_id,
            "is_deleted": is_deleted,
            "created_at_dt": created_at_dt,
            "shared_post_id": shared_post_id,
            "conversation_id": conversation_id,
            "is_disappearing": is_disappearing,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_comment_likes(
    request: Request,
    db: Session,
):

    query = db.query(models.CommentLikes)

    comment_likes_all = query.all()
    comment_likes_all = (
        [new_data.to_dict() for new_data in comment_likes_all]
        if comment_likes_all
        else comment_likes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_all": comment_likes_all},
    }
    return res


async def delete_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        follows_deleted = record_to_delete.to_dict()
    else:
        follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_deleted": follows_deleted},
    }
    return res


async def get_hashtags(
    request: Request,
    db: Session,
):

    query = db.query(models.Hashtags)

    hashtags_all = query.all()
    hashtags_all = (
        [new_data.to_dict() for new_data in hashtags_all]
        if hashtags_all
        else hashtags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_all": hashtags_all},
    }
    return res


async def get_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Hashtags)
    query = query.filter(and_(models.Hashtags.id == id))

    hashtags_one = query.first()

    hashtags_one = (
        (
            hashtags_one.to_dict()
            if hasattr(hashtags_one, "to_dict")
            else vars(hashtags_one)
        )
        if hashtags_one
        else hashtags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_one": hashtags_one},
    }
    return res


async def post_hashtags(
    request: Request,
    db: Session,
    raw_data: schemas.PostHashtags,
):
    tag: str = raw_data.tag
    usage_count: Union[int, float] = raw_data.usage_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tag": tag,
        "usage_count": usage_count,
        "created_at_dt": created_at_dt,
    }
    new_hashtags = models.Hashtags(**record_to_be_added)
    db.add(new_hashtags)
    db.commit()
    db.refresh(new_hashtags)
    hashtags_inserted_record = new_hashtags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_inserted_record": hashtags_inserted_record},
    }
    return res


async def put_hashtags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHashtagsId,
):
    id: str = raw_data.id
    tag: str = raw_data.tag
    usage_count: Union[int, float] = raw_data.usage_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Hashtags)
    query = query.filter(and_(models.Hashtags.id == id))
    hashtags_edited_record = query.first()

    if hashtags_edited_record:
        for key, value in {
            "id": id,
            "tag": tag,
            "usage_count": usage_count,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hashtags_edited_record, key, value)

        db.commit()

        db.refresh(hashtags_edited_record)

        hashtags_edited_record = (
            hashtags_edited_record.to_dict()
            if hasattr(hashtags_edited_record, "to_dict")
            else vars(hashtags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_edited_record": hashtags_edited_record},
    }
    return res


async def delete_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Hashtags)
    query = query.filter(and_(models.Hashtags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hashtags_deleted = record_to_delete.to_dict()
    else:
        hashtags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hashtags_deleted": hashtags_deleted},
    }
    return res


async def get_content_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.ContentCategories)

    content_categories_all = query.all()
    content_categories_all = (
        [new_data.to_dict() for new_data in content_categories_all]
        if content_categories_all
        else content_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_categories_all": content_categories_all},
    }
    return res


async def get_content_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentCategories)
    query = query.filter(and_(models.ContentCategories.id == id))

    content_categories_one = query.first()

    content_categories_one = (
        (
            content_categories_one.to_dict()
            if hasattr(content_categories_one, "to_dict")
            else vars(content_categories_one)
        )
        if content_categories_one
        else content_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_categories_one": content_categories_one},
    }
    return res


async def post_content_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostContentCategories,
):
    name: str = raw_data.name
    icon_url: str = raw_data.icon_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "icon_url": icon_url,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_content_categories = models.ContentCategories(**record_to_be_added)
    db.add(new_content_categories)
    db.commit()
    db.refresh(new_content_categories)
    content_categories_inserted_record = new_content_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "content_categories_inserted_record": content_categories_inserted_record
        },
    }
    return res


async def put_content_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContentCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    icon_url: str = raw_data.icon_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ContentCategories)
    query = query.filter(and_(models.ContentCategories.id == id))
    content_categories_edited_record = query.first()

    if content_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "icon_url": icon_url,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(content_categories_edited_record, key, value)

        db.commit()

        db.refresh(content_categories_edited_record)

        content_categories_edited_record = (
            content_categories_edited_record.to_dict()
            if hasattr(content_categories_edited_record, "to_dict")
            else vars(content_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_categories_edited_record": content_categories_edited_record},
    }
    return res


async def get_post_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostHashtags)
    query = query.filter(and_(models.PostHashtags.id == id))

    post_hashtags_one = query.first()

    post_hashtags_one = (
        (
            post_hashtags_one.to_dict()
            if hasattr(post_hashtags_one, "to_dict")
            else vars(post_hashtags_one)
        )
        if post_hashtags_one
        else post_hashtags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_one": post_hashtags_one},
    }
    return res


async def post_post_hashtags(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostHashtags,
):
    post_id: Union[int, float] = raw_data.post_id
    hashtag_id: Union[int, float] = raw_data.hashtag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "hashtag_id": hashtag_id,
        "created_at_dt": created_at_dt,
    }
    new_post_hashtags = models.PostHashtags(**record_to_be_added)
    db.add(new_post_hashtags)
    db.commit()
    db.refresh(new_post_hashtags)
    post_hashtags_inserted_record = new_post_hashtags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_inserted_record": post_hashtags_inserted_record},
    }
    return res


async def put_post_hashtags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostHashtagsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    hashtag_id: Union[int, float] = raw_data.hashtag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostHashtags)
    query = query.filter(and_(models.PostHashtags.id == id))
    post_hashtags_edited_record = query.first()

    if post_hashtags_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "hashtag_id": hashtag_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(post_hashtags_edited_record, key, value)

        db.commit()

        db.refresh(post_hashtags_edited_record)

        post_hashtags_edited_record = (
            post_hashtags_edited_record.to_dict()
            if hasattr(post_hashtags_edited_record, "to_dict")
            else vars(post_hashtags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_edited_record": post_hashtags_edited_record},
    }
    return res


async def delete_post_hashtags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostHashtags)
    query = query.filter(and_(models.PostHashtags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_hashtags_deleted = record_to_delete.to_dict()
    else:
        post_hashtags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_hashtags_deleted": post_hashtags_deleted},
    }
    return res


async def delete_content_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentCategories)
    query = query.filter(and_(models.ContentCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        content_categories_deleted = record_to_delete.to_dict()
    else:
        content_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_categories_deleted": content_categories_deleted},
    }
    return res


async def get_conversations(
    request: Request,
    db: Session,
):

    query = db.query(models.Conversations)

    conversations_all = query.all()
    conversations_all = (
        [new_data.to_dict() for new_data in conversations_all]
        if conversations_all
        else conversations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_all": conversations_all},
    }
    return res


async def get_conversations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))

    conversations_one = query.first()

    conversations_one = (
        (
            conversations_one.to_dict()
            if hasattr(conversations_one, "to_dict")
            else vars(conversations_one)
        )
        if conversations_one
        else conversations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_one": conversations_one},
    }
    return res


async def get_stories(
    request: Request,
    db: Session,
):

    query = db.query(models.Stories)

    stories_all = query.all()
    stories_all = (
        [new_data.to_dict() for new_data in stories_all] if stories_all else stories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_all": stories_all},
    }
    return res


async def get_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    stories_one = query.first()

    stories_one = (
        (
            stories_one.to_dict()
            if hasattr(stories_one, "to_dict")
            else vars(stories_one)
        )
        if stories_one
        else stories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_one": stories_one},
    }
    return res


async def post_stories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStories,
):
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    swipe_up_url: str = raw_data.swipe_up_url
    sticker_data: str = raw_data.sticker_data
    caption_text: str = raw_data.caption_text
    view_count: Union[int, float] = raw_data.view_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "media_url": media_url,
        "media_type": media_type,
        "view_count": view_count,
        "caption_text": caption_text,
        "sticker_data": sticker_data,
        "swipe_up_url": swipe_up_url,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "duration_seconds": duration_seconds,
    }
    new_stories = models.Stories(**record_to_be_added)
    db.add(new_stories)
    db.commit()
    db.refresh(new_stories)
    stories_inserted_record = new_stories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_inserted_record": stories_inserted_record},
    }
    return res


async def put_stories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    swipe_up_url: str = raw_data.swipe_up_url
    sticker_data: str = raw_data.sticker_data
    caption_text: str = raw_data.caption_text
    view_count: Union[int, float] = raw_data.view_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))
    stories_edited_record = query.first()

    if stories_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "media_url": media_url,
            "media_type": media_type,
            "view_count": view_count,
            "caption_text": caption_text,
            "sticker_data": sticker_data,
            "swipe_up_url": swipe_up_url,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(stories_edited_record, key, value)

        db.commit()

        db.refresh(stories_edited_record)

        stories_edited_record = (
            stories_edited_record.to_dict()
            if hasattr(stories_edited_record, "to_dict")
            else vars(stories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_edited_record": stories_edited_record},
    }
    return res


async def delete_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stories_deleted = record_to_delete.to_dict()
    else:
        stories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_deleted": stories_deleted},
    }
    return res


async def post_conversations(
    request: Request,
    db: Session,
    raw_data: schemas.PostConversations,
):
    is_group: Union[int, float] = raw_data.is_group
    group_name: str = raw_data.group_name
    group_avatar_url: str = raw_data.group_avatar_url
    last_message_at_dt: str = convert_to_datetime(raw_data.last_message_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_group": is_group,
        "group_name": group_name,
        "created_at_dt": created_at_dt,
        "group_avatar_url": group_avatar_url,
        "last_message_at_dt": last_message_at_dt,
    }
    new_conversations = models.Conversations(**record_to_be_added)
    db.add(new_conversations)
    db.commit()
    db.refresh(new_conversations)
    conversations_inserted_record = new_conversations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_inserted_record": conversations_inserted_record},
    }
    return res


async def put_conversations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutConversationsId,
):
    id: str = raw_data.id
    is_group: Union[int, float] = raw_data.is_group
    group_name: str = raw_data.group_name
    group_avatar_url: str = raw_data.group_avatar_url
    last_message_at_dt: str = convert_to_datetime(raw_data.last_message_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))
    conversations_edited_record = query.first()

    if conversations_edited_record:
        for key, value in {
            "id": id,
            "is_group": is_group,
            "group_name": group_name,
            "created_at_dt": created_at_dt,
            "group_avatar_url": group_avatar_url,
            "last_message_at_dt": last_message_at_dt,
        }.items():
            setattr(conversations_edited_record, key, value)

        db.commit()

        db.refresh(conversations_edited_record)

        conversations_edited_record = (
            conversations_edited_record.to_dict()
            if hasattr(conversations_edited_record, "to_dict")
            else vars(conversations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_edited_record": conversations_edited_record},
    }
    return res


async def delete_conversations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        conversations_deleted = record_to_delete.to_dict()
    else:
        conversations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_deleted": conversations_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    website_url: str = raw_data.website_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
    post_count: Union[int, float] = raw_data.post_count
    is_private: Union[int, float] = raw_data.is_private
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "is_private": is_private,
        "post_count": post_count,
        "website_url": website_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "follower_count": follower_count,
        "following_count": following_count,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    website_url: str = raw_data.website_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
    post_count: Union[int, float] = raw_data.post_count
    is_private: Union[int, float] = raw_data.is_private
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "is_private": is_private,
            "post_count": post_count,
            "website_url": website_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "follower_count": follower_count,
            "following_count": following_count,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_post_saves(
    request: Request,
    db: Session,
):

    query = db.query(models.PostSaves)

    post_saves_all = query.all()
    post_saves_all = (
        [new_data.to_dict() for new_data in post_saves_all]
        if post_saves_all
        else post_saves_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_saves_all": post_saves_all},
    }
    return res


async def get_post_saves_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostSaves)
    query = query.filter(and_(models.PostSaves.id == id))

    post_saves_one = query.first()

    post_saves_one = (
        (
            post_saves_one.to_dict()
            if hasattr(post_saves_one, "to_dict")
            else vars(post_saves_one)
        )
        if post_saves_one
        else post_saves_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_saves_one": post_saves_one},
    }
    return res


async def post_post_saves(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostSaves,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    collection_id: Union[int, float] = raw_data.collection_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "collection_id": collection_id,
        "created_at_dt": created_at_dt,
    }
    new_post_saves = models.PostSaves(**record_to_be_added)
    db.add(new_post_saves)
    db.commit()
    db.refresh(new_post_saves)
    post_saves_inserted_record = new_post_saves.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_saves_inserted_record": post_saves_inserted_record},
    }
    return res


async def put_post_saves_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostSavesId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    collection_id: Union[int, float] = raw_data.collection_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostSaves)
    query = query.filter(and_(models.PostSaves.id == id))
    post_saves_edited_record = query.first()

    if post_saves_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "collection_id": collection_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(post_saves_edited_record, key, value)

        db.commit()

        db.refresh(post_saves_edited_record)

        post_saves_edited_record = (
            post_saves_edited_record.to_dict()
            if hasattr(post_saves_edited_record, "to_dict")
            else vars(post_saves_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_saves_edited_record": post_saves_edited_record},
    }
    return res


async def get_message_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.MessageReactions)

    message_reactions_all = query.all()
    message_reactions_all = (
        [new_data.to_dict() for new_data in message_reactions_all]
        if message_reactions_all
        else message_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_all": message_reactions_all},
    }
    return res


async def delete_post_saves_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostSaves)
    query = query.filter(and_(models.PostSaves.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_saves_deleted = record_to_delete.to_dict()
    else:
        post_saves_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_saves_deleted": post_saves_deleted},
    }
    return res


async def get_save_collections(
    request: Request,
    db: Session,
):

    query = db.query(models.SaveCollections)

    save_collections_all = query.all()
    save_collections_all = (
        [new_data.to_dict() for new_data in save_collections_all]
        if save_collections_all
        else save_collections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"save_collections_all": save_collections_all},
    }
    return res


async def get_conversation_participants(
    request: Request,
    db: Session,
):

    query = db.query(models.ConversationParticipants)

    conversation_participants_all = query.all()
    conversation_participants_all = (
        [new_data.to_dict() for new_data in conversation_participants_all]
        if conversation_participants_all
        else conversation_participants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversation_participants_all": conversation_participants_all},
    }
    return res


async def get_conversation_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ConversationParticipants)
    query = query.filter(and_(models.ConversationParticipants.id == id))

    conversation_participants_one = query.first()

    conversation_participants_one = (
        (
            conversation_participants_one.to_dict()
            if hasattr(conversation_participants_one, "to_dict")
            else vars(conversation_participants_one)
        )
        if conversation_participants_one
        else conversation_participants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversation_participants_one": conversation_participants_one},
    }
    return res


async def post_conversation_participants(
    request: Request,
    db: Session,
    raw_data: schemas.PostConversationParticipants,
):
    conversation_id: Union[int, float] = raw_data.conversation_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    last_read_at_dt: str = convert_to_datetime(raw_data.last_read_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "joined_at_dt": joined_at_dt,
        "conversation_id": conversation_id,
        "last_read_at_dt": last_read_at_dt,
    }
    new_conversation_participants = models.ConversationParticipants(
        **record_to_be_added
    )
    db.add(new_conversation_participants)
    db.commit()
    db.refresh(new_conversation_participants)
    conversation_participants_inserted_record = new_conversation_participants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "conversation_participants_inserted_record": conversation_participants_inserted_record
        },
    }
    return res


async def get_comment_likes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommentLikes)
    query = query.filter(and_(models.CommentLikes.id == id))

    comment_likes_one = query.first()

    comment_likes_one = (
        (
            comment_likes_one.to_dict()
            if hasattr(comment_likes_one, "to_dict")
            else vars(comment_likes_one)
        )
        if comment_likes_one
        else comment_likes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_one": comment_likes_one},
    }
    return res


async def post_comment_likes(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommentLikes,
):
    comment_id: Union[int, float] = raw_data.comment_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "comment_id": comment_id,
        "created_at_dt": created_at_dt,
    }
    new_comment_likes = models.CommentLikes(**record_to_be_added)
    db.add(new_comment_likes)
    db.commit()
    db.refresh(new_comment_likes)
    comment_likes_inserted_record = new_comment_likes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_inserted_record": comment_likes_inserted_record},
    }
    return res


async def put_comment_likes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentLikesId,
):
    id: str = raw_data.id
    comment_id: Union[int, float] = raw_data.comment_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CommentLikes)
    query = query.filter(and_(models.CommentLikes.id == id))
    comment_likes_edited_record = query.first()

    if comment_likes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "comment_id": comment_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(comment_likes_edited_record, key, value)

        db.commit()

        db.refresh(comment_likes_edited_record)

        comment_likes_edited_record = (
            comment_likes_edited_record.to_dict()
            if hasattr(comment_likes_edited_record, "to_dict")
            else vars(comment_likes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_edited_record": comment_likes_edited_record},
    }
    return res


async def delete_comment_likes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommentLikes)
    query = query.filter(and_(models.CommentLikes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comment_likes_deleted = record_to_delete.to_dict()
    else:
        comment_likes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comment_likes_deleted": comment_likes_deleted},
    }
    return res


async def put_conversation_participants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutConversationParticipantsId,
):
    id: str = raw_data.id
    conversation_id: Union[int, float] = raw_data.conversation_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    last_read_at_dt: str = convert_to_datetime(raw_data.last_read_at_dt)

    query = db.query(models.ConversationParticipants)
    query = query.filter(and_(models.ConversationParticipants.id == id))
    conversation_participants_edited_record = query.first()

    if conversation_participants_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "joined_at_dt": joined_at_dt,
            "conversation_id": conversation_id,
            "last_read_at_dt": last_read_at_dt,
        }.items():
            setattr(conversation_participants_edited_record, key, value)

        db.commit()

        db.refresh(conversation_participants_edited_record)

        conversation_participants_edited_record = (
            conversation_participants_edited_record.to_dict()
            if hasattr(conversation_participants_edited_record, "to_dict")
            else vars(conversation_participants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "conversation_participants_edited_record": conversation_participants_edited_record
        },
    }
    return res


async def delete_conversation_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ConversationParticipants)
    query = query.filter(and_(models.ConversationParticipants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        conversation_participants_deleted = record_to_delete.to_dict()
    else:
        conversation_participants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "conversation_participants_deleted": conversation_participants_deleted
        },
    }
    return res


async def get_save_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaveCollections)
    query = query.filter(and_(models.SaveCollections.id == id))

    save_collections_one = query.first()

    save_collections_one = (
        (
            save_collections_one.to_dict()
            if hasattr(save_collections_one, "to_dict")
            else vars(save_collections_one)
        )
        if save_collections_one
        else save_collections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"save_collections_one": save_collections_one},
    }
    return res


async def post_save_collections(
    request: Request,
    db: Session,
    raw_data: schemas.PostSaveCollections,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    cover_url: str = raw_data.cover_url
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "cover_url": cover_url,
        "is_default": is_default,
        "created_at_dt": created_at_dt,
    }
    new_save_collections = models.SaveCollections(**record_to_be_added)
    db.add(new_save_collections)
    db.commit()
    db.refresh(new_save_collections)
    save_collections_inserted_record = new_save_collections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"save_collections_inserted_record": save_collections_inserted_record},
    }
    return res


async def put_save_collections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSaveCollectionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    cover_url: str = raw_data.cover_url
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SaveCollections)
    query = query.filter(and_(models.SaveCollections.id == id))
    save_collections_edited_record = query.first()

    if save_collections_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "cover_url": cover_url,
            "is_default": is_default,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(save_collections_edited_record, key, value)

        db.commit()

        db.refresh(save_collections_edited_record)

        save_collections_edited_record = (
            save_collections_edited_record.to_dict()
            if hasattr(save_collections_edited_record, "to_dict")
            else vars(save_collections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"save_collections_edited_record": save_collections_edited_record},
    }
    return res


async def delete_save_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaveCollections)
    query = query.filter(and_(models.SaveCollections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        save_collections_deleted = record_to_delete.to_dict()
    else:
        save_collections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"save_collections_deleted": save_collections_deleted},
    }
    return res


async def get_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.Posts)

    posts_all = query.all()
    posts_all = (
        [new_data.to_dict() for new_data in posts_all] if posts_all else posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_all": posts_all},
    }
    return res


async def get_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    posts_one = query.first()

    posts_one = (
        (posts_one.to_dict() if hasattr(posts_one, "to_dict") else vars(posts_one))
        if posts_one
        else posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_one": posts_one},
    }
    return res


async def post_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    caption: str = raw_data.caption
    media_type: str = raw_data.media_type
    location_name: str = raw_data.location_name
    comment_count: Union[int, float] = raw_data.comment_count
    save_count: Union[int, float] = raw_data.save_count
    reaction_fire_count: Union[int, float] = raw_data.reaction_fire_count
    reaction_heart_count: Union[int, float] = raw_data.reaction_heart_count
    reaction_wow_count: Union[int, float] = raw_data.reaction_wow_count
    reaction_laugh_count: Union[int, float] = raw_data.reaction_laugh_count
    reaction_sad_count: Union[int, float] = raw_data.reaction_sad_count
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "caption": caption,
        "user_id": user_id,
        "media_url": media_url,
        "is_deleted": is_deleted,
        "media_type": media_type,
        "save_count": save_count,
        "comment_count": comment_count,
        "created_at_dt": created_at_dt,
        "location_name": location_name,
        "updated_at_dt": updated_at_dt,
        "reaction_sad_count": reaction_sad_count,
        "reaction_wow_count": reaction_wow_count,
        "reaction_fire_count": reaction_fire_count,
        "reaction_heart_count": reaction_heart_count,
        "reaction_laugh_count": reaction_laugh_count,
    }
    new_posts = models.Posts(**record_to_be_added)
    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)
    posts_inserted_record = new_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_inserted_record": posts_inserted_record},
    }
    return res


async def put_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    caption: str = raw_data.caption
    media_type: str = raw_data.media_type
    location_name: str = raw_data.location_name
    comment_count: Union[int, float] = raw_data.comment_count
    save_count: Union[int, float] = raw_data.save_count
    reaction_fire_count: Union[int, float] = raw_data.reaction_fire_count
    reaction_heart_count: Union[int, float] = raw_data.reaction_heart_count
    reaction_wow_count: Union[int, float] = raw_data.reaction_wow_count
    reaction_laugh_count: Union[int, float] = raw_data.reaction_laugh_count
    reaction_sad_count: Union[int, float] = raw_data.reaction_sad_count
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))
    posts_edited_record = query.first()

    if posts_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "user_id": user_id,
            "media_url": media_url,
            "is_deleted": is_deleted,
            "media_type": media_type,
            "save_count": save_count,
            "comment_count": comment_count,
            "created_at_dt": created_at_dt,
            "location_name": location_name,
            "updated_at_dt": updated_at_dt,
            "reaction_sad_count": reaction_sad_count,
            "reaction_wow_count": reaction_wow_count,
            "reaction_fire_count": reaction_fire_count,
            "reaction_heart_count": reaction_heart_count,
            "reaction_laugh_count": reaction_laugh_count,
        }.items():
            setattr(posts_edited_record, key, value)

        db.commit()

        db.refresh(posts_edited_record)

        posts_edited_record = (
            posts_edited_record.to_dict()
            if hasattr(posts_edited_record, "to_dict")
            else vars(posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_edited_record": posts_edited_record},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_post_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.PostCategories)

    post_categories_all = query.all()
    post_categories_all = (
        [new_data.to_dict() for new_data in post_categories_all]
        if post_categories_all
        else post_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_categories_all": post_categories_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    recipient_id: Union[int, float] = raw_data.recipient_id
    actor_id: Union[int, float] = raw_data.actor_id
    notification_type: str = raw_data.notification_type
    reference_id: Union[int, float] = raw_data.reference_id
    reference_type: str = raw_data.reference_type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "actor_id": actor_id,
        "recipient_id": recipient_id,
        "reference_id": reference_id,
        "created_at_dt": created_at_dt,
        "reference_type": reference_type,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    recipient_id: Union[int, float] = raw_data.recipient_id
    actor_id: Union[int, float] = raw_data.actor_id
    notification_type: str = raw_data.notification_type
    reference_id: Union[int, float] = raw_data.reference_id
    reference_type: str = raw_data.reference_type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "actor_id": actor_id,
            "recipient_id": recipient_id,
            "reference_id": reference_id,
            "created_at_dt": created_at_dt,
            "reference_type": reference_type,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def delete_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        posts_deleted = record_to_delete.to_dict()
    else:
        posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_deleted": posts_deleted},
    }
    return res


async def get_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_post_media_items(
    request: Request,
    db: Session,
):

    query = db.query(models.PostMediaItems)

    post_media_items_all = query.all()
    post_media_items_all = (
        [new_data.to_dict() for new_data in post_media_items_all]
        if post_media_items_all
        else post_media_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_items_all": post_media_items_all},
    }
    return res


async def get_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    body: str = raw_data.body
    like_count: Union[int, float] = raw_data.like_count
    parent_comment_id: Union[int, float] = raw_data.parent_comment_id
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "post_id": post_id,
        "user_id": user_id,
        "is_deleted": is_deleted,
        "like_count": like_count,
        "created_at_dt": created_at_dt,
        "parent_comment_id": parent_comment_id,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
    }
    return res


async def get_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    message_reactions_one = query.first()

    message_reactions_one = (
        (
            message_reactions_one.to_dict()
            if hasattr(message_reactions_one, "to_dict")
            else vars(message_reactions_one)
        )
        if message_reactions_one
        else message_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_one": message_reactions_one},
    }
    return res


async def get_creator_analytics(
    request: Request,
    db: Session,
):

    query = db.query(models.CreatorAnalytics)

    creator_analytics_all = query.all()
    creator_analytics_all = (
        [new_data.to_dict() for new_data in creator_analytics_all]
        if creator_analytics_all
        else creator_analytics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creator_analytics_all": creator_analytics_all},
    }
    return res


async def post_message_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessageReactions,
):
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_emoji: str = raw_data.reaction_emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "message_id": message_id,
        "created_at_dt": created_at_dt,
        "reaction_emoji": reaction_emoji,
    }
    new_message_reactions = models.MessageReactions(**record_to_be_added)
    db.add(new_message_reactions)
    db.commit()
    db.refresh(new_message_reactions)
    message_reactions_inserted_record = new_message_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "message_reactions_inserted_record": message_reactions_inserted_record
        },
    }
    return res


async def get_creator_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreatorAnalytics)
    query = query.filter(and_(models.CreatorAnalytics.id == id))

    creator_analytics_one = query.first()

    creator_analytics_one = (
        (
            creator_analytics_one.to_dict()
            if hasattr(creator_analytics_one, "to_dict")
            else vars(creator_analytics_one)
        )
        if creator_analytics_one
        else creator_analytics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creator_analytics_one": creator_analytics_one},
    }
    return res


async def post_creator_analytics(
    request: Request,
    db: Session,
    raw_data: schemas.PostCreatorAnalytics,
):
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    follower_count: Union[int, float] = raw_data.follower_count
    follower_delta: Union[int, float] = raw_data.follower_delta
    total_post_reach: Union[int, float] = raw_data.total_post_reach
    total_reactions: Union[int, float] = raw_data.total_reactions
    total_saves: Union[int, float] = raw_data.total_saves
    total_shares: Union[int, float] = raw_data.total_shares
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "total_saves": total_saves,
        "total_shares": total_shares,
        "created_at_dt": created_at_dt,
        "snapshot_date": snapshot_date,
        "follower_count": follower_count,
        "follower_delta": follower_delta,
        "total_reactions": total_reactions,
        "total_post_reach": total_post_reach,
    }
    new_creator_analytics = models.CreatorAnalytics(**record_to_be_added)
    db.add(new_creator_analytics)
    db.commit()
    db.refresh(new_creator_analytics)
    creator_analytics_inserted_record = new_creator_analytics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "creator_analytics_inserted_record": creator_analytics_inserted_record
        },
    }
    return res


async def get_post_media_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostMediaItems)
    query = query.filter(and_(models.PostMediaItems.id == id))

    post_media_items_one = query.first()

    post_media_items_one = (
        (
            post_media_items_one.to_dict()
            if hasattr(post_media_items_one, "to_dict")
            else vars(post_media_items_one)
        )
        if post_media_items_one
        else post_media_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_items_one": post_media_items_one},
    }
    return res


async def post_post_media_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostMediaItems,
):
    post_id: Union[int, float] = raw_data.post_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "media_url": media_url,
        "media_type": media_type,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_post_media_items = models.PostMediaItems(**record_to_be_added)
    db.add(new_post_media_items)
    db.commit()
    db.refresh(new_post_media_items)
    post_media_items_inserted_record = new_post_media_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_items_inserted_record": post_media_items_inserted_record},
    }
    return res


async def put_post_media_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostMediaItemsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostMediaItems)
    query = query.filter(and_(models.PostMediaItems.id == id))
    post_media_items_edited_record = query.first()

    if post_media_items_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "media_url": media_url,
            "media_type": media_type,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(post_media_items_edited_record, key, value)

        db.commit()

        db.refresh(post_media_items_edited_record)

        post_media_items_edited_record = (
            post_media_items_edited_record.to_dict()
            if hasattr(post_media_items_edited_record, "to_dict")
            else vars(post_media_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_items_edited_record": post_media_items_edited_record},
    }
    return res


async def delete_post_media_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostMediaItems)
    query = query.filter(and_(models.PostMediaItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_media_items_deleted = record_to_delete.to_dict()
    else:
        post_media_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_media_items_deleted": post_media_items_deleted},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    body: str = raw_data.body
    like_count: Union[int, float] = raw_data.like_count
    parent_comment_id: Union[int, float] = raw_data.parent_comment_id
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "post_id": post_id,
            "user_id": user_id,
            "is_deleted": is_deleted,
            "like_count": like_count,
            "created_at_dt": created_at_dt,
            "parent_comment_id": parent_comment_id,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def delete_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
    }
    return res


async def put_creator_analytics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCreatorAnalyticsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    follower_count: Union[int, float] = raw_data.follower_count
    follower_delta: Union[int, float] = raw_data.follower_delta
    total_post_reach: Union[int, float] = raw_data.total_post_reach
    total_reactions: Union[int, float] = raw_data.total_reactions
    total_saves: Union[int, float] = raw_data.total_saves
    total_shares: Union[int, float] = raw_data.total_shares
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CreatorAnalytics)
    query = query.filter(and_(models.CreatorAnalytics.id == id))
    creator_analytics_edited_record = query.first()

    if creator_analytics_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "total_saves": total_saves,
            "total_shares": total_shares,
            "created_at_dt": created_at_dt,
            "snapshot_date": snapshot_date,
            "follower_count": follower_count,
            "follower_delta": follower_delta,
            "total_reactions": total_reactions,
            "total_post_reach": total_post_reach,
        }.items():
            setattr(creator_analytics_edited_record, key, value)

        db.commit()

        db.refresh(creator_analytics_edited_record)

        creator_analytics_edited_record = (
            creator_analytics_edited_record.to_dict()
            if hasattr(creator_analytics_edited_record, "to_dict")
            else vars(creator_analytics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creator_analytics_edited_record": creator_analytics_edited_record},
    }
    return res


async def delete_creator_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreatorAnalytics)
    query = query.filter(and_(models.CreatorAnalytics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        creator_analytics_deleted = record_to_delete.to_dict()
    else:
        creator_analytics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"creator_analytics_deleted": creator_analytics_deleted},
    }
    return res


async def get_story_highlight_items(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryHighlightItems)

    story_highlight_items_all = query.all()
    story_highlight_items_all = (
        [new_data.to_dict() for new_data in story_highlight_items_all]
        if story_highlight_items_all
        else story_highlight_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlight_items_all": story_highlight_items_all},
    }
    return res


async def get_story_highlight_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlightItems)
    query = query.filter(and_(models.StoryHighlightItems.id == id))

    story_highlight_items_one = query.first()

    story_highlight_items_one = (
        (
            story_highlight_items_one.to_dict()
            if hasattr(story_highlight_items_one, "to_dict")
            else vars(story_highlight_items_one)
        )
        if story_highlight_items_one
        else story_highlight_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlight_items_one": story_highlight_items_one},
    }
    return res


async def get_story_views(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryViews)

    story_views_all = query.all()
    story_views_all = (
        [new_data.to_dict() for new_data in story_views_all]
        if story_views_all
        else story_views_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_all": story_views_all},
    }
    return res


async def put_message_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessageReactionsId,
):
    id: str = raw_data.id
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_emoji: str = raw_data.reaction_emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))
    message_reactions_edited_record = query.first()

    if message_reactions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "message_id": message_id,
            "created_at_dt": created_at_dt,
            "reaction_emoji": reaction_emoji,
        }.items():
            setattr(message_reactions_edited_record, key, value)

        db.commit()

        db.refresh(message_reactions_edited_record)

        message_reactions_edited_record = (
            message_reactions_edited_record.to_dict()
            if hasattr(message_reactions_edited_record, "to_dict")
            else vars(message_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_edited_record": message_reactions_edited_record},
    }
    return res


async def delete_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        message_reactions_deleted = record_to_delete.to_dict()
    else:
        message_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_deleted": message_reactions_deleted},
    }
    return res


async def get_post_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostCategories)
    query = query.filter(and_(models.PostCategories.id == id))

    post_categories_one = query.first()

    post_categories_one = (
        (
            post_categories_one.to_dict()
            if hasattr(post_categories_one, "to_dict")
            else vars(post_categories_one)
        )
        if post_categories_one
        else post_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_categories_one": post_categories_one},
    }
    return res


async def post_post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostCategories,
):
    post_id: Union[int, float] = raw_data.post_id
    category_id: Union[int, float] = raw_data.category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "category_id": category_id,
        "created_at_dt": created_at_dt,
    }
    new_post_categories = models.PostCategories(**record_to_be_added)
    db.add(new_post_categories)
    db.commit()
    db.refresh(new_post_categories)
    post_categories_inserted_record = new_post_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_categories_inserted_record": post_categories_inserted_record},
    }
    return res


async def put_post_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostCategoriesId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    category_id: Union[int, float] = raw_data.category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostCategories)
    query = query.filter(and_(models.PostCategories.id == id))
    post_categories_edited_record = query.first()

    if post_categories_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(post_categories_edited_record, key, value)

        db.commit()

        db.refresh(post_categories_edited_record)

        post_categories_edited_record = (
            post_categories_edited_record.to_dict()
            if hasattr(post_categories_edited_record, "to_dict")
            else vars(post_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_categories_edited_record": post_categories_edited_record},
    }
    return res


async def delete_post_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostCategories)
    query = query.filter(and_(models.PostCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_categories_deleted = record_to_delete.to_dict()
    else:
        post_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_categories_deleted": post_categories_deleted},
    }
    return res


async def get_story_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryReactions)

    story_reactions_all = query.all()
    story_reactions_all = (
        [new_data.to_dict() for new_data in story_reactions_all]
        if story_reactions_all
        else story_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_all": story_reactions_all},
    }
    return res


async def get_story_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryReactions)
    query = query.filter(and_(models.StoryReactions.id == id))

    story_reactions_one = query.first()

    story_reactions_one = (
        (
            story_reactions_one.to_dict()
            if hasattr(story_reactions_one, "to_dict")
            else vars(story_reactions_one)
        )
        if story_reactions_one
        else story_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_one": story_reactions_one},
    }
    return res


async def post_story_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryReactions,
):
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_emoji: str = raw_data.reaction_emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "story_id": story_id,
        "created_at_dt": created_at_dt,
        "reaction_emoji": reaction_emoji,
    }
    new_story_reactions = models.StoryReactions(**record_to_be_added)
    db.add(new_story_reactions)
    db.commit()
    db.refresh(new_story_reactions)
    story_reactions_inserted_record = new_story_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_inserted_record": story_reactions_inserted_record},
    }
    return res


async def put_story_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryReactionsId,
):
    id: str = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_emoji: str = raw_data.reaction_emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StoryReactions)
    query = query.filter(and_(models.StoryReactions.id == id))
    story_reactions_edited_record = query.first()

    if story_reactions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "story_id": story_id,
            "created_at_dt": created_at_dt,
            "reaction_emoji": reaction_emoji,
        }.items():
            setattr(story_reactions_edited_record, key, value)

        db.commit()

        db.refresh(story_reactions_edited_record)

        story_reactions_edited_record = (
            story_reactions_edited_record.to_dict()
            if hasattr(story_reactions_edited_record, "to_dict")
            else vars(story_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_edited_record": story_reactions_edited_record},
    }
    return res


async def delete_story_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryReactions)
    query = query.filter(and_(models.StoryReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_reactions_deleted = record_to_delete.to_dict()
    else:
        story_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_reactions_deleted": story_reactions_deleted},
    }
    return res


async def post_story_highlight_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryHighlightItems,
):
    highlight_id: Union[int, float] = raw_data.highlight_id
    story_id: Union[int, float] = raw_data.story_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "story_id": story_id,
        "added_at_dt": added_at_dt,
        "highlight_id": highlight_id,
    }
    new_story_highlight_items = models.StoryHighlightItems(**record_to_be_added)
    db.add(new_story_highlight_items)
    db.commit()
    db.refresh(new_story_highlight_items)
    story_highlight_items_inserted_record = new_story_highlight_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "story_highlight_items_inserted_record": story_highlight_items_inserted_record
        },
    }
    return res


async def put_story_highlight_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryHighlightItemsId,
):
    id: str = raw_data.id
    highlight_id: Union[int, float] = raw_data.highlight_id
    story_id: Union[int, float] = raw_data.story_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.StoryHighlightItems)
    query = query.filter(and_(models.StoryHighlightItems.id == id))
    story_highlight_items_edited_record = query.first()

    if story_highlight_items_edited_record:
        for key, value in {
            "id": id,
            "story_id": story_id,
            "added_at_dt": added_at_dt,
            "highlight_id": highlight_id,
        }.items():
            setattr(story_highlight_items_edited_record, key, value)

        db.commit()

        db.refresh(story_highlight_items_edited_record)

        story_highlight_items_edited_record = (
            story_highlight_items_edited_record.to_dict()
            if hasattr(story_highlight_items_edited_record, "to_dict")
            else vars(story_highlight_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "story_highlight_items_edited_record": story_highlight_items_edited_record
        },
    }
    return res


async def delete_story_highlight_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlightItems)
    query = query.filter(and_(models.StoryHighlightItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_highlight_items_deleted = record_to_delete.to_dict()
    else:
        story_highlight_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlight_items_deleted": story_highlight_items_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_story_views_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryViews)
    query = query.filter(and_(models.StoryViews.id == id))

    story_views_one = query.first()

    story_views_one = (
        (
            story_views_one.to_dict()
            if hasattr(story_views_one, "to_dict")
            else vars(story_views_one)
        )
        if story_views_one
        else story_views_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_one": story_views_one},
    }
    return res


async def post_story_views(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryViews,
):
    story_id: Union[int, float] = raw_data.story_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    record_to_be_added = {
        "story_id": story_id,
        "viewer_id": viewer_id,
        "viewed_at_dt": viewed_at_dt,
    }
    new_story_views = models.StoryViews(**record_to_be_added)
    db.add(new_story_views)
    db.commit()
    db.refresh(new_story_views)
    story_views_inserted_record = new_story_views.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_inserted_record": story_views_inserted_record},
    }
    return res


async def put_story_views_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryViewsId,
):
    id: str = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    query = db.query(models.StoryViews)
    query = query.filter(and_(models.StoryViews.id == id))
    story_views_edited_record = query.first()

    if story_views_edited_record:
        for key, value in {
            "id": id,
            "story_id": story_id,
            "viewer_id": viewer_id,
            "viewed_at_dt": viewed_at_dt,
        }.items():
            setattr(story_views_edited_record, key, value)

        db.commit()

        db.refresh(story_views_edited_record)

        story_views_edited_record = (
            story_views_edited_record.to_dict()
            if hasattr(story_views_edited_record, "to_dict")
            else vars(story_views_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_edited_record": story_views_edited_record},
    }
    return res


async def delete_story_views_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryViews)
    query = query.filter(and_(models.StoryViews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_views_deleted = record_to_delete.to_dict()
    else:
        story_views_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_views_deleted": story_views_deleted},
    }
    return res


async def get_story_highlights(
    request: Request,
    db: Session,
):

    query = db.query(models.StoryHighlights)

    story_highlights_all = query.all()
    story_highlights_all = (
        [new_data.to_dict() for new_data in story_highlights_all]
        if story_highlights_all
        else story_highlights_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_all": story_highlights_all},
    }
    return res


async def get_story_highlights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlights)
    query = query.filter(and_(models.StoryHighlights.id == id))

    story_highlights_one = query.first()

    story_highlights_one = (
        (
            story_highlights_one.to_dict()
            if hasattr(story_highlights_one, "to_dict")
            else vars(story_highlights_one)
        )
        if story_highlights_one
        else story_highlights_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_one": story_highlights_one},
    }
    return res


async def post_story_highlights(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryHighlights,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    cover_url: str = raw_data.cover_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "cover_url": cover_url,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_story_highlights = models.StoryHighlights(**record_to_be_added)
    db.add(new_story_highlights)
    db.commit()
    db.refresh(new_story_highlights)
    story_highlights_inserted_record = new_story_highlights.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_inserted_record": story_highlights_inserted_record},
    }
    return res


async def put_story_highlights_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryHighlightsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    cover_url: str = raw_data.cover_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StoryHighlights)
    query = query.filter(and_(models.StoryHighlights.id == id))
    story_highlights_edited_record = query.first()

    if story_highlights_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "cover_url": cover_url,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(story_highlights_edited_record, key, value)

        db.commit()

        db.refresh(story_highlights_edited_record)

        story_highlights_edited_record = (
            story_highlights_edited_record.to_dict()
            if hasattr(story_highlights_edited_record, "to_dict")
            else vars(story_highlights_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_edited_record": story_highlights_edited_record},
    }
    return res


async def delete_story_highlights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoryHighlights)
    query = query.filter(and_(models.StoryHighlights.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_highlights_deleted = record_to_delete.to_dict()
    else:
        story_highlights_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_highlights_deleted": story_highlights_deleted},
    }
    return res


async def get_user_interests(
    request: Request,
    db: Session,
):

    query = db.query(models.UserInterests)

    user_interests_all = query.all()
    user_interests_all = (
        [new_data.to_dict() for new_data in user_interests_all]
        if user_interests_all
        else user_interests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_all": user_interests_all},
    }
    return res


async def get_user_interests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserInterests)
    query = query.filter(and_(models.UserInterests.id == id))

    user_interests_one = query.first()

    user_interests_one = (
        (
            user_interests_one.to_dict()
            if hasattr(user_interests_one, "to_dict")
            else vars(user_interests_one)
        )
        if user_interests_one
        else user_interests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_one": user_interests_one},
    }
    return res


async def post_user_interests(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserInterests,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "category_id": category_id,
        "created_at_dt": created_at_dt,
    }
    new_user_interests = models.UserInterests(**record_to_be_added)
    db.add(new_user_interests)
    db.commit()
    db.refresh(new_user_interests)
    user_interests_inserted_record = new_user_interests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_inserted_record": user_interests_inserted_record},
    }
    return res


async def put_user_interests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserInterestsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserInterests)
    query = query.filter(and_(models.UserInterests.id == id))
    user_interests_edited_record = query.first()

    if user_interests_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_interests_edited_record, key, value)

        db.commit()

        db.refresh(user_interests_edited_record)

        user_interests_edited_record = (
            user_interests_edited_record.to_dict()
            if hasattr(user_interests_edited_record, "to_dict")
            else vars(user_interests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_edited_record": user_interests_edited_record},
    }
    return res


async def delete_user_interests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserInterests)
    query = query.filter(and_(models.UserInterests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_interests_deleted = record_to_delete.to_dict()
    else:
        user_interests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_interests_deleted": user_interests_deleted},
    }
    return res
