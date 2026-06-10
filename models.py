from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CommentLikes(Base):
    __tablename__ = "comment_likes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    comment_id = Column(Integer)
    user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Comments(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    user_id = Column(Integer)
    body = Column(String)
    like_count = Column(Integer)
    parent_comment_id = Column(Integer, nullable=True)
    is_deleted = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ContentCategories(Base):
    __tablename__ = "content_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    icon_url = Column(String, nullable=True)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ConversationParticipants(Base):
    __tablename__ = "conversation_participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer)
    user_id = Column(Integer)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Conversations(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    is_group = Column(Integer)
    group_name = Column(String, nullable=True)
    group_avatar_url = Column(String, nullable=True)
    last_message_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CreatorAnalytics(Base):
    __tablename__ = "creator_analytics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    snapshot_date = Column(String)
    follower_count = Column(Integer)
    follower_delta = Column(Integer)
    total_post_reach = Column(Integer)
    total_reactions = Column(Integer)
    total_saves = Column(Integer)
    total_shares = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Follows(Base):
    __tablename__ = "follows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    follower_id = Column(Integer)
    following_id = Column(Integer)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Hashtags(Base):
    __tablename__ = "hashtags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tag = Column(String)
    usage_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MessageReactions(Base):
    __tablename__ = "message_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(Integer)
    user_id = Column(Integer)
    reaction_emoji = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Messages(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer)
    sender_id = Column(Integer)
    body = Column(String, nullable=True)
    media_url = Column(String, nullable=True)
    shared_post_id = Column(Integer, nullable=True)
    is_disappearing = Column(Integer)
    is_deleted = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_id = Column(Integer)
    actor_id = Column(Integer)
    notification_type = Column(String)
    reference_id = Column(Integer, nullable=True)
    reference_type = Column(String, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostCategories(Base):
    __tablename__ = "post_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    category_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostHashtags(Base):
    __tablename__ = "post_hashtags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    hashtag_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostMediaItems(Base):
    __tablename__ = "post_media_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    media_url = Column(String)
    media_type = Column(String)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostReactions(Base):
    __tablename__ = "post_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    user_id = Column(Integer)
    reaction_type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostSaves(Base):
    __tablename__ = "post_saves"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    user_id = Column(Integer)
    collection_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Posts(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    media_url = Column(String)
    caption = Column(String, nullable=True)
    media_type = Column(String)
    location_name = Column(String, nullable=True)
    comment_count = Column(Integer)
    save_count = Column(Integer)
    reaction_fire_count = Column(Integer)
    reaction_heart_count = Column(Integer)
    reaction_wow_count = Column(Integer)
    reaction_laugh_count = Column(Integer)
    reaction_sad_count = Column(Integer)
    is_deleted = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    website_url = Column(String, nullable=True)
    follower_count = Column(Integer)
    following_count = Column(Integer)
    post_count = Column(Integer)
    is_private = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SaveCollections(Base):
    __tablename__ = "save_collections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    cover_url = Column(String, nullable=True)
    is_default = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Stories(Base):
    __tablename__ = "stories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    media_url = Column(String)
    media_type = Column(String)
    duration_seconds = Column(Integer)
    swipe_up_url = Column(String, nullable=True)
    sticker_data = Column(String, nullable=True)
    caption_text = Column(String, nullable=True)
    view_count = Column(Integer)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryHighlightItems(Base):
    __tablename__ = "story_highlight_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    highlight_id = Column(Integer)
    story_id = Column(Integer)
    added_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryHighlights(Base):
    __tablename__ = "story_highlights"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    cover_url = Column(String, nullable=True)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryReactions(Base):
    __tablename__ = "story_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    story_id = Column(Integer)
    user_id = Column(Integer)
    reaction_emoji = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoryViews(Base):
    __tablename__ = "story_views"

    id = Column(Integer, primary_key=True, autoincrement=True)
    story_id = Column(Integer)
    viewer_id = Column(Integer)
    viewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserInterests(Base):
    __tablename__ = "user_interests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    category_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


