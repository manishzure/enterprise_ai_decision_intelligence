from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy databse models
    """

    pass





# Why do we need this?
# In SQLAlchemy, every database model inherits from Base.