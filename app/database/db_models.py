from sqlalchemy import Column, Integer, String, ForeignKey,DateTime,Text,Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
import uuid
from app.database.database_connection import Base,SessionLocal


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Users(Base):
    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    user_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    department = Column(String, nullable=False)
    role = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)

    logins = relationship("UserLogin", back_populates="user")
    projects = relationship("Projects", back_populates="user")
    answers = relationship("Answers", back_populates="user")
    charter_versions = relationship("CharterVersions", back_populates="user")
    charters = relationship("Charters", back_populates="user")
    charter_sections = relationship("CharterSections", back_populates="user")
    
    
    
    


class UserLogin(Base):
    __tablename__ = "user_login"
    session_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    login_time = Column(DateTime, nullable=False)
    logout_time = Column(DateTime, nullable=False)
    ip_address = Column(String, nullable=False)

    user = relationship("Users", back_populates="logins")


class Projects(Base):
    __tablename__ = "projects"
    project_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    project_title = Column(String, nullable=False)
    department = Column(String, nullable=False)
    budget = Column(Numeric, nullable=False)
    sponsor = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    complexity_score = Column(Integer, nullable=False)
    managed_by = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    

    owner = relationship("Users", back_populates="projects")
    answers = relationship("Answers", back_populates="projects")
    charter = relationship("Charters", back_populates="projects")
    

class CharterSections(Base):
    __tablename__ = "charter_sections"
    charter_id = Column(UUID(as_uuid=True), ForeignKey("charters.charter_id"), nullable=False)
    section_name = Column(Text, nullable=False)
    section_json = Column(JSON, nullable=False)
    updated_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    updated_at = Column(DateTime, nullable=False)

    charter = relationship("Charter", back_populates="charter_sections")
    user = relationship("Users", back_populates="charter_sections")


class QuestionOptions(Base):
    __tablename__ = "question_options"
    option_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.question_id"), nullable=False)
    option_key = Column(String, nullable=False)
    option_text = Column(String, nullable=False)
    option_score = Column(Integer, nullable=False)
    order_index = Column(Integer, nullable=False)

    question = relationship("Questions", back_populates="question_options")
    answers = relationship("Answers", back_populates="question_options")


class Charters(Base):
    __tablename__ = "charters"
    charter_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id"),unique=True, nullable=False)
    charter_json = Column(JSON, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False)
    last_modified_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    last_modified_at = Column(DateTime(timezone=True), nullable=False)
    current_pdf = Column(Text, nullable=False)

    project = relationship("Projects", back_populates="charters")
    user = relationship("Users", back_populates="charters")



class CharterVersions(Base):
    __tablename__ = "charter_versions"
    version_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    charter_id = Column(UUID(as_uuid=True), ForeignKey("charters.charter_id"), nullable=False)
    version_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    version_at = Column(DateTime(timezone=True), nullable=False)
    charter_json = Column(JSON, nullable=False)


    charter = relationship("Charters", back_populates="charter_versions")
    user = relationship("Users", back_populates="charter_versions")
    

class Questions(Base):
    __tablename__ = "questions"
    question_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    question_text = Column(Text, nullable=False)
    question_type = Column(String, nullable=False)
    order_index = Column(Integer, nullable=False)
    
    

    


    

class Answers(Base):
    __tablename__ = "answers"
    answer_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4())
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id"), nullable=False)
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.question_id"), nullable=False)
    selected_option_id = Column(UUID(as_uuid=True), ForeignKey("question_options.option_id"), nullable=False)
    answered_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    text_value = Column(text, nullable=False)
    numeric_value = Column(Integer, nullable=False)
    boolean_value = Column(Boolean, nullable=False)
    answered_at = Column(DateTime, nullable=False)


    project = relationship("Projects", back_populates="answers")
    question = relationship("Questions", back_populates="answers")
    user = relationship("Users", back_populates="answers")
    selected_option = relationship("QuestionOptions", back_populates="answers")
    
    