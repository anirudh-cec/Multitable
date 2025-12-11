# models.py
import uuid
from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime, Text, Numeric, Boolean,
    BigInteger, PrimaryKeyConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship
from app.database.database_connection import Base  # keep your existing Base

# ---------- Users ----------
class Users(Base):
    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    department = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=False), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=False), nullable=False, server_default=func.now(), onupdate=func.now())

    # relationships
    logins = relationship("UserLogin", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("Projects", back_populates="owner", cascade="all, delete-orphan")
    answers = relationship("Answers", back_populates="user", cascade="all, delete-orphan")

    # charter relationships: created_by and last_modified_by (two separate FK roles)
    created_charters = relationship(
        "Charters",
        back_populates="created_by_user",
        foreign_keys="Charters.created_by",
        cascade="all, delete-orphan"
    )
    modified_charters = relationship(
        "Charters",
        back_populates="last_modified_by_user",
        foreign_keys="Charters.last_modified_by",
        cascade="all, delete-orphan"
    )

    # charter versions authored by this user
    charter_versions = relationship("CharterVersions", back_populates="version_by_user", cascade="all, delete-orphan")

    # charter sections updated by this user
    charter_sections = relationship("CharterSections", back_populates="user", cascade="all, delete-orphan")


# ---------- UserLogin ----------
class UserLogin(Base):
    __tablename__ = "user_login"

    session_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    login_time = Column(DateTime(timezone=False), nullable=False, server_default=func.now())
    logout_time = Column(DateTime(timezone=False), nullable=True)
    ip_address = Column(String(255), nullable=True)

    user = relationship("Users", back_populates="logins")


# ---------- Projects ----------
class Projects(Base):
    __tablename__ = "projects"

    project_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    project_title = Column(String(255), nullable=False)
    department = Column(String(255), nullable=False)
    budget = Column(Numeric, nullable=True)
    sponsor = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    complexity_score = Column(Integer, nullable=True)
    managed_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=False), nullable=False, server_default=func.now())

    owner = relationship("Users", back_populates="projects")
    answers = relationship("Answers", back_populates="project", cascade="all, delete-orphan")

    # one-to-one to Charters (Charters.project_id is unique in the ERD)
    charter = relationship("Charters", back_populates="project", uselist=False, cascade="all, delete-orphan")


# ---------- Charters ----------
class Charters(Base):
    __tablename__ = "charters"

    charter_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id"), unique=True, nullable=False)
    charter_json = Column(JSON, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    last_modified_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    last_modified_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    current_pdf = Column(Text, nullable=True)

    # relationships
    project = relationship("Projects", back_populates="charter")
    created_by_user = relationship("Users", back_populates="created_charters", foreign_keys=[created_by])
    last_modified_by_user = relationship("Users", back_populates="modified_charters", foreign_keys=[last_modified_by])

    sections = relationship("CharterSections", back_populates="charter", cascade="all, delete-orphan")
    versions = relationship("CharterVersions", back_populates="charter", cascade="all, delete-orphan")


# ---------- CharterSections ----------
class CharterSections(Base):
    __tablename__ = "charter_sections"
    # composite primary key: (charter_id, section_name)
    charter_id = Column(UUID(as_uuid=True), ForeignKey("charters.charter_id"), nullable=False)
    section_name = Column(Text, nullable=False)
    section_json = Column(JSON, nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        PrimaryKeyConstraint("charter_id", "section_name", name="pk_charter_sections"),
    )

    charter = relationship("Charters", back_populates="sections")
    user = relationship("Users", back_populates="charter_sections")


# ---------- CharterVersions ----------
class CharterVersions(Base):
    __tablename__ = "charter_versions"

    # ERD used a bigserial for version id; represent that as BigInteger autoincrement
    version_id = Column(BigInteger, primary_key=True, autoincrement=True)
    charter_id = Column(UUID(as_uuid=True), ForeignKey("charters.charter_id"), nullable=False)
    version_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    version_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    charter_json = Column(JSON, nullable=False)

    charter = relationship("Charters", back_populates="versions")
    version_by_user = relationship("Users", back_populates="charter_versions")


# ---------- Questions ----------
class Questions(Base):
    __tablename__ = "questions"

    question_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(255), nullable=False)
    order_index = Column(Integer, nullable=True)

    question_options = relationship("QuestionOptions", back_populates="question", cascade="all, delete-orphan")
    answers = relationship("Answers", back_populates="question", cascade="all, delete-orphan")


# ---------- QuestionOptions ----------
class QuestionOptions(Base):
    __tablename__ = "question_options"

    option_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.question_id"), nullable=False)
    option_key = Column(String(255), nullable=False)
    option_text = Column(String(1024), nullable=True)
    option_score = Column(Integer, nullable=True)
    order_index = Column(Integer, nullable=True)

    question = relationship("Questions", back_populates="question_options")
    answers = relationship("Answers", back_populates="selected_option", cascade="all, delete-orphan")


# ---------- Answers ----------
class Answers(Base):
    __tablename__ = "answers"

    answer_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id"), nullable=False)
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.question_id"), nullable=False)
    selected_option_id = Column(UUID(as_uuid=True), ForeignKey("question_options.option_id"), nullable=True)
    answered_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)

    text_value = Column(Text, nullable=True)
    numeric_value = Column(Numeric, nullable=True)
    boolean_value = Column(Boolean, nullable=True)
    answered_at = Column(DateTime(timezone=False), nullable=False, server_default=func.now())

    project = relationship("Projects", back_populates="answers")
    question = relationship("Questions", back_populates="answers")
    user = relationship("Users", back_populates="answers", foreign_keys=[answered_by_user_id])
    selected_option = relationship("QuestionOptions", back_populates="answers", foreign_keys=[selected_option_id])
