from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


# Enums for better type safety
class PostStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    SCHEDULED = "scheduled"
    PRIVATE = "private"


class CommentStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    SPAM = "spam"
    TRASH = "trash"


class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class MenuItemTarget(str, Enum):
    SELF = "_self"
    BLANK = "_blank"
    PARENT = "_parent"
    TOP = "_top"


# User Management Models
class Role(SQLModel, table=True):
    __tablename__ = "roles"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=50, unique=True, index=True)
    description: str = Field(default="", max_length=255)
    is_system: bool = Field(default=False)  # Built-in roles like admin, editor
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    users: List["User"] = Relationship(back_populates="role")
    permissions: List["Permission"] = Relationship(back_populates="role")


class Permission(SQLModel, table=True):
    __tablename__ = "permissions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    role_id: int = Field(foreign_key="roles.id")
    resource: str = Field(max_length=100)  # e.g., "posts", "pages", "users"
    action: str = Field(max_length=50)  # e.g., "create", "read", "update", "delete"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    role: Role = Relationship(back_populates="permissions")


class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(max_length=50, unique=True, index=True)
    email: str = Field(max_length=255, unique=True, index=True)
    password_hash: str = Field(max_length=255)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    display_name: str = Field(max_length=200)
    bio: str = Field(default="", max_length=1000)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    status: UserStatus = Field(default=UserStatus.ACTIVE)
    role_id: int = Field(foreign_key="roles.id")
    last_login: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    role: Role = Relationship(back_populates="users")
    posts: List["Post"] = Relationship(back_populates="author")
    pages: List["Page"] = Relationship(back_populates="author")
    comments: List["Comment"] = Relationship(back_populates="author")


# Content Management Models
class Category(SQLModel, table=True):
    __tablename__ = "categories"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True, index=True)
    slug: str = Field(max_length=100, unique=True, index=True)
    description: str = Field(default="", max_length=500)
    parent_id: Optional[int] = Field(default=None, foreign_key="categories.id")
    sort_order: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    parent: Optional["Category"] = Relationship(back_populates="children")
    children: List["Category"] = Relationship(back_populates="parent")
    posts: List["Post"] = Relationship(back_populates="category")


class Tag(SQLModel, table=True):
    __tablename__ = "tags"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True, index=True)
    slug: str = Field(max_length=100, unique=True, index=True)
    description: str = Field(default="", max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Post(SQLModel, table=True):
    __tablename__ = "posts"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=255, index=True)
    slug: str = Field(max_length=255, unique=True, index=True)
    content: str = Field(default="")
    excerpt: str = Field(default="", max_length=500)
    featured_image_url: Optional[str] = Field(default=None, max_length=500)
    status: PostStatus = Field(default=PostStatus.DRAFT, index=True)
    author_id: int = Field(foreign_key="users.id", index=True)
    category_id: Optional[int] = Field(default=None, foreign_key="categories.id", index=True)
    published_at: Optional[datetime] = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # SEO fields
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    meta_keywords: Optional[str] = Field(default=None, max_length=255)
    canonical_url: Optional[str] = Field(default=None, max_length=500)

    # Engagement metrics
    view_count: int = Field(default=0)
    comment_count: int = Field(default=0)
    like_count: int = Field(default=0)

    # Relationships
    author: User = Relationship(back_populates="posts")
    category: Optional[Category] = Relationship(back_populates="posts")
    comments: List["Comment"] = Relationship(back_populates="post")


class Page(SQLModel, table=True):
    __tablename__ = "pages"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=255, index=True)
    slug: str = Field(max_length=255, unique=True, index=True)
    content: str = Field(default="")
    featured_image_url: Optional[str] = Field(default=None, max_length=500)
    status: PostStatus = Field(default=PostStatus.DRAFT, index=True)
    author_id: int = Field(foreign_key="users.id", index=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="pages.id")
    template: str = Field(default="default", max_length=100)
    sort_order: int = Field(default=0)
    is_homepage: bool = Field(default=False)
    show_in_menu: bool = Field(default=True)
    published_at: Optional[datetime] = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # SEO fields
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    meta_keywords: Optional[str] = Field(default=None, max_length=255)
    canonical_url: Optional[str] = Field(default=None, max_length=500)

    # Page layout customization
    layout_config: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Relationships
    author: User = Relationship(back_populates="pages")
    parent: Optional["Page"] = Relationship(back_populates="children")
    children: List["Page"] = Relationship(back_populates="parent")


class Comment(SQLModel, table=True):
    __tablename__ = "comments"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    post_id: int = Field(foreign_key="posts.id", index=True)
    author_id: Optional[int] = Field(default=None, foreign_key="users.id")
    author_name: str = Field(max_length=100)
    author_email: str = Field(max_length=255)
    author_url: Optional[str] = Field(default=None, max_length=500)
    content: str = Field(max_length=2000)
    status: CommentStatus = Field(default=CommentStatus.PENDING, index=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="comments.id")
    ip_address: Optional[str] = Field(default=None, max_length=45)
    user_agent: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    post: Post = Relationship(back_populates="comments")
    author: Optional[User] = Relationship(back_populates="comments")
    parent: Optional["Comment"] = Relationship(back_populates="replies")
    replies: List["Comment"] = Relationship(back_populates="parent")


# Menu Management Models
class Menu(SQLModel, table=True):
    __tablename__ = "menus"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True, index=True)
    location: str = Field(max_length=50, index=True)  # primary, footer, sidebar
    description: str = Field(default="", max_length=255)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    items: List["MenuItem"] = Relationship(back_populates="menu")


class MenuItem(SQLModel, table=True):
    __tablename__ = "menu_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    menu_id: int = Field(foreign_key="menus.id", index=True)
    title: str = Field(max_length=255)
    url: str = Field(max_length=500)
    target: MenuItemTarget = Field(default=MenuItemTarget.SELF)
    css_classes: str = Field(default="", max_length=255)
    parent_id: Optional[int] = Field(default=None, foreign_key="menu_items.id")
    sort_order: int = Field(default=0, index=True)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    menu: Menu = Relationship(back_populates="items")
    parent: Optional["MenuItem"] = Relationship(back_populates="children")
    children: List["MenuItem"] = Relationship(back_populates="parent")


# Theme Customization Models
class ThemeSettings(SQLModel, table=True):
    __tablename__ = "theme_settings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    site_title: str = Field(default="My CMS Site", max_length=255)
    site_description: str = Field(default="", max_length=500)
    site_logo_url: Optional[str] = Field(default=None, max_length=500)
    favicon_url: Optional[str] = Field(default=None, max_length=500)
    primary_color: str = Field(default="#007cba", max_length=7)
    secondary_color: str = Field(default="#005a87", max_length=7)
    accent_color: str = Field(default="#ff6900", max_length=7)
    background_color: str = Field(default="#ffffff", max_length=7)
    text_color: str = Field(default="#333333", max_length=7)
    link_color: str = Field(default="#0073aa", max_length=7)
    font_family: str = Field(default="Arial, sans-serif", max_length=255)
    custom_css: str = Field(default="")
    custom_js: str = Field(default="")
    theme_name: str = Field(default="default", max_length=100)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class PageTemplate(SQLModel, table=True):
    __tablename__ = "page_templates"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True, index=True)
    description: str = Field(default="", max_length=255)
    template_config: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    is_system: bool = Field(default=False)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Media Management Models
class Media(SQLModel, table=True):
    __tablename__ = "media"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str = Field(max_length=255, index=True)
    original_filename: str = Field(max_length=255)
    file_path: str = Field(max_length=500)
    file_url: str = Field(max_length=500)
    mime_type: str = Field(max_length=100, index=True)
    file_size: int = Field(default=0)
    width: Optional[int] = Field(default=None)
    height: Optional[int] = Field(default=None)
    alt_text: str = Field(default="", max_length=255)
    caption: str = Field(default="", max_length=500)
    description: str = Field(default="", max_length=1000)
    uploaded_by: int = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    uploader: User = Relationship()


# SEO and Analytics Models
class SeoSettings(SQLModel, table=True):
    __tablename__ = "seo_settings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    site_title: str = Field(default="", max_length=255)
    site_description: str = Field(default="", max_length=500)
    default_meta_title: str = Field(default="", max_length=255)
    default_meta_description: str = Field(default="", max_length=500)
    robots_txt: str = Field(default="")
    google_analytics_id: Optional[str] = Field(default=None, max_length=50)
    google_search_console_id: Optional[str] = Field(default=None, max_length=100)
    facebook_app_id: Optional[str] = Field(default=None, max_length=50)
    twitter_username: Optional[str] = Field(default=None, max_length=50)
    enable_sitemap: bool = Field(default=True)
    enable_breadcrumbs: bool = Field(default=True)
    noindex_categories: bool = Field(default=False)
    noindex_tags: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Redirect(SQLModel, table=True):
    __tablename__ = "redirects"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    from_url: str = Field(max_length=500, unique=True, index=True)
    to_url: str = Field(max_length=500)
    status_code: int = Field(default=301)  # 301 or 302
    is_active: bool = Field(default=True, index=True)
    hit_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# System Settings Models
class SystemSettings(SQLModel, table=True):
    __tablename__ = "system_settings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    setting_key: str = Field(max_length=100, unique=True, index=True)
    setting_value: str = Field(default="")
    setting_type: str = Field(default="string", max_length=50)  # string, int, bool, json
    description: str = Field(default="", max_length=255)
    is_system: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas for validation and API
class UserCreate(SQLModel, table=False):
    username: str = Field(max_length=50)
    email: str = Field(max_length=255)
    password: str = Field(min_length=8)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    display_name: str = Field(max_length=200)
    role_id: int


class UserUpdate(SQLModel, table=False):
    username: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=255)
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    display_name: Optional[str] = Field(default=None, max_length=200)
    bio: Optional[str] = Field(default=None, max_length=1000)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    status: Optional[UserStatus] = Field(default=None)
    role_id: Optional[int] = Field(default=None)


class PostCreate(SQLModel, table=False):
    title: str = Field(max_length=255)
    slug: str = Field(max_length=255)
    content: str = Field(default="")
    excerpt: str = Field(default="", max_length=500)
    featured_image_url: Optional[str] = Field(default=None, max_length=500)
    status: PostStatus = Field(default=PostStatus.DRAFT)
    category_id: Optional[int] = Field(default=None)
    tag_ids: List[int] = Field(default=[])
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    published_at: Optional[datetime] = Field(default=None)


class PostUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=255)
    slug: Optional[str] = Field(default=None, max_length=255)
    content: Optional[str] = Field(default=None)
    excerpt: Optional[str] = Field(default=None, max_length=500)
    featured_image_url: Optional[str] = Field(default=None, max_length=500)
    status: Optional[PostStatus] = Field(default=None)
    category_id: Optional[int] = Field(default=None)
    tag_ids: Optional[List[int]] = Field(default=None)
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    published_at: Optional[datetime] = Field(default=None)


class PageCreate(SQLModel, table=False):
    title: str = Field(max_length=255)
    slug: str = Field(max_length=255)
    content: str = Field(default="")
    featured_image_url: Optional[str] = Field(default=None, max_length=500)
    status: PostStatus = Field(default=PostStatus.DRAFT)
    parent_id: Optional[int] = Field(default=None)
    template: str = Field(default="default", max_length=100)
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    layout_config: Dict[str, Any] = Field(default={})
    published_at: Optional[datetime] = Field(default=None)


class PageUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=255)
    slug: Optional[str] = Field(default=None, max_length=255)
    content: Optional[str] = Field(default=None)
    featured_image_url: Optional[str] = Field(default=None, max_length=500)
    status: Optional[PostStatus] = Field(default=None)
    parent_id: Optional[int] = Field(default=None)
    template: Optional[str] = Field(default=None, max_length=100)
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    layout_config: Optional[Dict[str, Any]] = Field(default=None)
    published_at: Optional[datetime] = Field(default=None)


class CommentCreate(SQLModel, table=False):
    post_id: int
    author_name: str = Field(max_length=100)
    author_email: str = Field(max_length=255)
    author_url: Optional[str] = Field(default=None, max_length=500)
    content: str = Field(max_length=2000)
    parent_id: Optional[int] = Field(default=None)


class CommentUpdate(SQLModel, table=False):
    content: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[CommentStatus] = Field(default=None)


class CategoryCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    slug: str = Field(max_length=100)
    description: str = Field(default="", max_length=500)
    parent_id: Optional[int] = Field(default=None)


class TagCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    slug: str = Field(max_length=100)
    description: str = Field(default="", max_length=500)


class MenuCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    location: str = Field(max_length=50)
    description: str = Field(default="", max_length=255)


class MenuItemCreate(SQLModel, table=False):
    menu_id: int
    title: str = Field(max_length=255)
    url: str = Field(max_length=500)
    target: MenuItemTarget = Field(default=MenuItemTarget.SELF)
    parent_id: Optional[int] = Field(default=None)
    sort_order: int = Field(default=0)


class RoleCreate(SQLModel, table=False):
    name: str = Field(max_length=50)
    description: str = Field(default="", max_length=255)


class PermissionCreate(SQLModel, table=False):
    role_id: int
    resource: str = Field(max_length=100)
    action: str = Field(max_length=50)


class ThemeSettingsUpdate(SQLModel, table=False):
    site_title: Optional[str] = Field(default=None, max_length=255)
    site_description: Optional[str] = Field(default=None, max_length=500)
    site_logo_url: Optional[str] = Field(default=None, max_length=500)
    primary_color: Optional[str] = Field(default=None, max_length=7)
    secondary_color: Optional[str] = Field(default=None, max_length=7)
    accent_color: Optional[str] = Field(default=None, max_length=7)
    background_color: Optional[str] = Field(default=None, max_length=7)
    text_color: Optional[str] = Field(default=None, max_length=7)
    custom_css: Optional[str] = Field(default=None)
    theme_name: Optional[str] = Field(default=None, max_length=100)
