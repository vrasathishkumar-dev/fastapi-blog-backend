import random
from datetime import datetime
from typing import List, Optional

# pyrefly: ignore [missing-import]
from fastapi import FastAPI, HTTPException, Query, status
# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field

app = FastAPI(
    title="News & Blog Backend API",
    description="Production-grade FastAPI application for managing blog posts.",
    version="1.0.0",
)


# --- Pydantic Schemas ---
class BlogCreate(BaseModel):
  title: str = Field(
      ...,
      min_length=3,
      max_length=100,
      description="The title of the blog post",
  )
  content: str = Field(
      ..., min_length=5, description="The main content of the blog post"
  )
  author: str = Field(
      default="Anonymous",
      max_length=50,
      description="Author name of the blog post",
  )


class BlogUpdate(BaseModel):
  title: Optional[str] = Field(
      None, min_length=3, max_length=100, description="Updated title"
  )
  content: Optional[str] = Field(
      None, min_length=5, description="Updated content"
  )
  author: Optional[str] = Field(None, max_length=50, description="Updated author")


class BlogPost(BaseModel):
  id: int
  title: str
  content: str
  author: str
  created_at: str


# --- In-Memory Predefined Sample Database ---
blogs_db: List[dict] = [
    {
        "id": 1001,
        "title": "Getting Started with FastAPI",
        "content": (
            "FastAPI is a modern, fast high-performance web framework for"
            " building APIs with Python."
        ),
        "author": "Alex Johnson",
        "created_at": "2026-07-23 10:00:00",
    },
    {
        "id": 1002,
        "title": "Python 3.14 Features and Improvements",
        "content": (
            "Exploring the new features, performance enhancements, and standard"
            " library updates in Python 3.14."
        ),
        "author": "Sarah Connor",
        "created_at": "2026-07-23 11:30:00",
    },
    {
        "id": 1003,
        "title": "Building Scalable Microservices",
        "content": (
            "Best practices for architecting microservices with asynchronous"
            " Python frameworks and REST APIs."
        ),
        "author": "Michael Scott",
        "created_at": "2026-07-23 14:15:00",
    },
]


# --- API Routes ---
@app.get("/", tags=["Health Check"])
def read_root():
  return {
      "status": "online",
      "message": "Welcome to the News & Blog Backend API!",
  }


@app.get(
    "/blogs",
    response_model=List[BlogPost],
    status_code=status.HTTP_200_OK,
    tags=["Blogs"],
)
def get_blogs(
    title: Optional[str] = Query(
        None,
        description="Filter or search blog posts by title (case-insensitive)",
    )
):
  """Fetch all blog posts.

  Optionally filter by title query parameter.
  """
  if title:
    filtered_blogs = [
        b for b in blogs_db if title.lower() in b["title"].lower()
    ]
    return filtered_blogs
  return blogs_db


@app.get(
    "/blogs/{blog_id}",
    response_model=BlogPost,
    status_code=status.HTTP_200_OK,
    tags=["Blogs"],
)
def get_blog_by_id(blog_id: int):
  """Fetch a single blog post by its unique ID.

  Returns 404 if not found.
  """
  for blog in blogs_db:
    if blog["id"] == blog_id:
      return blog

  raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail=f"Blog with ID '{blog_id}' not found.",
  )


@app.post(
    "/blogs",
    response_model=BlogPost,
    status_code=status.HTTP_201_CREATED,
    tags=["Blogs"],
)
def create_blog(payload: BlogCreate):
  """Create a new blog post.

  Generates a random unique ID, timestamps the entry, appends it to the list,
  and returns the created object.
  """
  # Generate a random unique integer ID between 1000 and 9999
  existing_ids = {b["id"] for b in blogs_db}
  new_id = random.randint(1000, 9999)
  while new_id in existing_ids:
    new_id = random.randint(1000, 9999)

  new_blog = {
      "id": new_id,
      "title": payload.title,
      "content": payload.content,
      "author": payload.author,
      "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
  }

  blogs_db.append(new_blog)
  return new_blog


@app.put(
    "/blogs/{blog_id}",
    response_model=BlogPost,
    status_code=status.HTTP_200_OK,
    tags=["Blogs"],
)
def update_blog(blog_id: int, payload: BlogUpdate):
  """Update an existing blog post by ID.

  Returns 404 if not found.
  """
  for blog in blogs_db:
    if blog["id"] == blog_id:
      if payload.title is not None:
        blog["title"] = payload.title
      if payload.content is not None:
        blog["content"] = payload.content
      if payload.author is not None:
        blog["author"] = payload.author
      return blog

  raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail=f"Blog with ID '{blog_id}' not found.",
  )


@app.delete(
    "/blogs/{blog_id}",
    status_code=status.HTTP_200_OK,
    tags=["Blogs"],
)
def delete_blog(blog_id: int):
  """Delete a blog post by ID.

  Returns 404 if not found.
  """
  for index, blog in enumerate(blogs_db):
    if blog["id"] == blog_id:
      deleted_blog = blogs_db.pop(index)
      return {
          "message": f"Blog with ID '{blog_id}' deleted successfully.",
          "deleted_blog": deleted_blog,
      }

  raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail=f"Blog with ID '{blog_id}' not found.",
  )

