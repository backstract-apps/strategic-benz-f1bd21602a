from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CommentLikes(BaseModel):
    comment_id: int
    user_id: int
    created_at_dt: Optional[Any]=None


class ReadCommentLikes(BaseModel):
    comment_id: int
    user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Comments(BaseModel):
    post_id: int
    user_id: int
    body: str
    like_count: int
    parent_comment_id: Optional[Union[int, float]]=None
    is_deleted: int
    created_at_dt: Optional[Any]=None


class ReadComments(BaseModel):
    post_id: int
    user_id: int
    body: str
    like_count: int
    parent_comment_id: Optional[Union[int, float]]=None
    is_deleted: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ContentCategories(BaseModel):
    name: str
    icon_url: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadContentCategories(BaseModel):
    name: str
    icon_url: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ConversationParticipants(BaseModel):
    conversation_id: int
    user_id: int
    joined_at_dt: Optional[Any]=None
    last_read_at_dt: Optional[Any]=None


class ReadConversationParticipants(BaseModel):
    conversation_id: int
    user_id: int
    joined_at_dt: Optional[Any]=None
    last_read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Conversations(BaseModel):
    is_group: int
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    last_message_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadConversations(BaseModel):
    is_group: int
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    last_message_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CreatorAnalytics(BaseModel):
    user_id: int
    snapshot_date: str
    follower_count: int
    follower_delta: int
    total_post_reach: int
    total_reactions: int
    total_saves: int
    total_shares: int
    created_at_dt: Optional[Any]=None


class ReadCreatorAnalytics(BaseModel):
    user_id: int
    snapshot_date: str
    follower_count: int
    follower_delta: int
    total_post_reach: int
    total_reactions: int
    total_saves: int
    total_shares: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Follows(BaseModel):
    follower_id: int
    following_id: int
    status: str
    created_at_dt: Optional[Any]=None


class ReadFollows(BaseModel):
    follower_id: int
    following_id: int
    status: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Hashtags(BaseModel):
    tag: str
    usage_count: int
    created_at_dt: Optional[Any]=None


class ReadHashtags(BaseModel):
    tag: str
    usage_count: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MessageReactions(BaseModel):
    message_id: int
    user_id: int
    reaction_emoji: str
    created_at_dt: Optional[Any]=None


class ReadMessageReactions(BaseModel):
    message_id: int
    user_id: int
    reaction_emoji: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    conversation_id: int
    sender_id: int
    body: Optional[str]=None
    media_url: Optional[str]=None
    shared_post_id: Optional[Union[int, float]]=None
    is_disappearing: int
    is_deleted: int
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    conversation_id: int
    sender_id: int
    body: Optional[str]=None
    media_url: Optional[str]=None
    shared_post_id: Optional[Union[int, float]]=None
    is_disappearing: int
    is_deleted: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    recipient_id: int
    actor_id: int
    notification_type: str
    reference_id: Optional[Union[int, float]]=None
    reference_type: Optional[str]=None
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    recipient_id: int
    actor_id: int
    notification_type: str
    reference_id: Optional[Union[int, float]]=None
    reference_type: Optional[str]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostCategories(BaseModel):
    post_id: int
    category_id: int
    created_at_dt: Optional[Any]=None


class ReadPostCategories(BaseModel):
    post_id: int
    category_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostHashtags(BaseModel):
    post_id: int
    hashtag_id: int
    created_at_dt: Optional[Any]=None


class ReadPostHashtags(BaseModel):
    post_id: int
    hashtag_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostMediaItems(BaseModel):
    post_id: int
    media_url: str
    media_type: str
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadPostMediaItems(BaseModel):
    post_id: int
    media_url: str
    media_type: str
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostReactions(BaseModel):
    post_id: int
    user_id: int
    reaction_type: str
    created_at_dt: Optional[Any]=None


class ReadPostReactions(BaseModel):
    post_id: int
    user_id: int
    reaction_type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostSaves(BaseModel):
    post_id: int
    user_id: int
    collection_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPostSaves(BaseModel):
    post_id: int
    user_id: int
    collection_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Posts(BaseModel):
    user_id: int
    media_url: str
    caption: Optional[str]=None
    media_type: str
    location_name: Optional[str]=None
    comment_count: int
    save_count: int
    reaction_fire_count: int
    reaction_heart_count: int
    reaction_wow_count: int
    reaction_laugh_count: int
    reaction_sad_count: int
    is_deleted: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPosts(BaseModel):
    user_id: int
    media_url: str
    caption: Optional[str]=None
    media_type: str
    location_name: Optional[str]=None
    comment_count: int
    save_count: int
    reaction_fire_count: int
    reaction_heart_count: int
    reaction_wow_count: int
    reaction_laugh_count: int
    reaction_sad_count: int
    is_deleted: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: int
    following_count: int
    post_count: int
    is_private: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: int
    following_count: int
    post_count: int
    is_private: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SaveCollections(BaseModel):
    user_id: int
    name: str
    cover_url: Optional[str]=None
    is_default: int
    created_at_dt: Optional[Any]=None


class ReadSaveCollections(BaseModel):
    user_id: int
    name: str
    cover_url: Optional[str]=None
    is_default: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Stories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    duration_seconds: int
    swipe_up_url: Optional[str]=None
    sticker_data: Optional[str]=None
    caption_text: Optional[str]=None
    view_count: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadStories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    duration_seconds: int
    swipe_up_url: Optional[str]=None
    sticker_data: Optional[str]=None
    caption_text: Optional[str]=None
    view_count: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryHighlightItems(BaseModel):
    highlight_id: int
    story_id: int
    added_at_dt: Optional[Any]=None


class ReadStoryHighlightItems(BaseModel):
    highlight_id: int
    story_id: int
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryHighlights(BaseModel):
    user_id: int
    title: str
    cover_url: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadStoryHighlights(BaseModel):
    user_id: int
    title: str
    cover_url: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryReactions(BaseModel):
    story_id: int
    user_id: int
    reaction_emoji: str
    created_at_dt: Optional[Any]=None


class ReadStoryReactions(BaseModel):
    story_id: int
    user_id: int
    reaction_emoji: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoryViews(BaseModel):
    story_id: int
    viewer_id: int
    viewed_at_dt: Optional[Any]=None


class ReadStoryViews(BaseModel):
    story_id: int
    viewer_id: int
    viewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserInterests(BaseModel):
    user_id: int
    category_id: int
    created_at_dt: Optional[Any]=None


class ReadUserInterests(BaseModel):
    user_id: int
    category_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPostReactions(BaseModel):
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFollows(BaseModel):
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFollowsId(BaseModel):
    id: str = Field(..., max_length=100)
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    conversation_id: Union[int, float] = Field(...)
    sender_id: Union[int, float] = Field(...)
    body: Optional[str]=None
    media_url: Optional[str]=None
    shared_post_id: Optional[Union[int, float]]=None
    is_disappearing: Union[int, float] = Field(...)
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    conversation_id: Union[int, float] = Field(...)
    sender_id: Union[int, float] = Field(...)
    body: Optional[str]=None
    media_url: Optional[str]=None
    shared_post_id: Optional[Union[int, float]]=None
    is_disappearing: Union[int, float] = Field(...)
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHashtags(BaseModel):
    tag: str = Field(..., max_length=100)
    usage_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHashtagsId(BaseModel):
    id: str = Field(..., max_length=100)
    tag: str = Field(..., max_length=100)
    usage_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContentCategories(BaseModel):
    name: str = Field(..., max_length=50)
    icon_url: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContentCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    icon_url: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostHashtags(BaseModel):
    post_id: Union[int, float] = Field(...)
    hashtag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostHashtagsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    hashtag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStories(BaseModel):
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    duration_seconds: Union[int, float] = Field(...)
    swipe_up_url: Optional[str]=None
    sticker_data: Optional[str]=None
    caption_text: Optional[str]=None
    view_count: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    duration_seconds: Union[int, float] = Field(...)
    swipe_up_url: Optional[str]=None
    sticker_data: Optional[str]=None
    caption_text: Optional[str]=None
    view_count: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostConversations(BaseModel):
    is_group: Union[int, float] = Field(...)
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    last_message_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutConversationsId(BaseModel):
    id: str = Field(..., max_length=100)
    is_group: Union[int, float] = Field(...)
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    last_message_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: Union[int, float] = Field(...)
    following_count: Union[int, float] = Field(...)
    post_count: Union[int, float] = Field(...)
    is_private: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    website_url: Optional[str]=None
    follower_count: Union[int, float] = Field(...)
    following_count: Union[int, float] = Field(...)
    post_count: Union[int, float] = Field(...)
    is_private: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostSaves(BaseModel):
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    collection_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostSavesId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    collection_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostConversationParticipants(BaseModel):
    conversation_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    joined_at_dt: Optional[str]=None
    last_read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommentLikes(BaseModel):
    comment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentLikesId(BaseModel):
    id: str = Field(..., max_length=100)
    comment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutConversationParticipantsId(BaseModel):
    id: str = Field(..., max_length=100)
    conversation_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    joined_at_dt: Optional[str]=None
    last_read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSaveCollections(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    cover_url: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSaveCollectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    cover_url: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPosts(BaseModel):
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    caption: Optional[str]=None
    media_type: str = Field(..., max_length=20)
    location_name: Optional[str]=None
    comment_count: Union[int, float] = Field(...)
    save_count: Union[int, float] = Field(...)
    reaction_fire_count: Union[int, float] = Field(...)
    reaction_heart_count: Union[int, float] = Field(...)
    reaction_wow_count: Union[int, float] = Field(...)
    reaction_laugh_count: Union[int, float] = Field(...)
    reaction_sad_count: Union[int, float] = Field(...)
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    caption: Optional[str]=None
    media_type: str = Field(..., max_length=20)
    location_name: Optional[str]=None
    comment_count: Union[int, float] = Field(...)
    save_count: Union[int, float] = Field(...)
    reaction_fire_count: Union[int, float] = Field(...)
    reaction_heart_count: Union[int, float] = Field(...)
    reaction_wow_count: Union[int, float] = Field(...)
    reaction_laugh_count: Union[int, float] = Field(...)
    reaction_sad_count: Union[int, float] = Field(...)
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    recipient_id: Union[int, float] = Field(...)
    actor_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=30)
    reference_id: Optional[Union[int, float]]=None
    reference_type: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_id: Union[int, float] = Field(...)
    actor_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=30)
    reference_id: Optional[Union[int, float]]=None
    reference_type: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostComments(BaseModel):
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    like_count: Union[int, float] = Field(...)
    parent_comment_id: Optional[Union[int, float]]=None
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessageReactions(BaseModel):
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_emoji: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCreatorAnalytics(BaseModel):
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    follower_count: Union[int, float] = Field(...)
    follower_delta: Union[int, float] = Field(...)
    total_post_reach: Union[int, float] = Field(...)
    total_reactions: Union[int, float] = Field(...)
    total_saves: Union[int, float] = Field(...)
    total_shares: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostMediaItems(BaseModel):
    post_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostMediaItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=20)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    like_count: Union[int, float] = Field(...)
    parent_comment_id: Optional[Union[int, float]]=None
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCreatorAnalyticsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    follower_count: Union[int, float] = Field(...)
    follower_delta: Union[int, float] = Field(...)
    total_post_reach: Union[int, float] = Field(...)
    total_reactions: Union[int, float] = Field(...)
    total_saves: Union[int, float] = Field(...)
    total_shares: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessageReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_emoji: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostCategories(BaseModel):
    post_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryReactions(BaseModel):
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_emoji: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction_emoji: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryHighlightItems(BaseModel):
    highlight_id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryHighlightItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    highlight_id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryViews(BaseModel):
    story_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryViewsId(BaseModel):
    id: str = Field(..., max_length=100)
    story_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryHighlights(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=50)
    cover_url: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryHighlightsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=50)
    cover_url: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserInterests(BaseModel):
    user_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserInterestsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPostReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_post_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFollowsIdQueryParams(BaseModel):
    """Query parameter validation for get_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFollowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for get_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContentCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_content_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for get_post_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostHashtagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_hashtags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContentCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_content_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetConversationsIdQueryParams(BaseModel):
    """Query parameter validation for get_conversations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteConversationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_conversations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostSavesIdQueryParams(BaseModel):
    """Query parameter validation for get_post_saves_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostSavesIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_saves_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetConversationParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for get_conversation_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentLikesIdQueryParams(BaseModel):
    """Query parameter validation for get_comment_likes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentLikesIdQueryParams(BaseModel):
    """Query parameter validation for delete_comment_likes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteConversationParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_conversation_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSaveCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_save_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSaveCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_save_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCreatorAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for get_creator_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostMediaItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_post_media_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostMediaItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_media_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCreatorAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for delete_creator_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryHighlightItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_highlight_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_post_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryHighlightItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_highlight_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryViewsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_views_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryViewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_views_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryHighlightsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_highlights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryHighlightsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_highlights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserInterestsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_interests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserInterestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_interests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
