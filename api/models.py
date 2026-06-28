from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, func
from app.database import Base
from datetime import datetime

class Inference(Base):
    """Modelo ORM para almacenar inferencias"""
    __tablename__ = "inferences"

    id = Column(Integer, primary_key=True, index=True)
    inference_id = Column(String(50), unique=True, nullable=False, index=True)
    driver_id = Column(Integer, nullable=False, index=True)

    # Input data (guardado como JSON)
    input_data = Column(JSON, nullable=False)

    # Output
    cluster = Column(Integer, nullable=False)
    cluster_label = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    class Config:
        from_attributes = True

    def __repr__(self):
        return f"<Inference(id={self.id}, driver_id={self.driver_id}, cluster={self.cluster})>"
