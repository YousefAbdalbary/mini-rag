from pydantic import BaseModel, Field, ConfigDict
from bson import ObjectId
class DataChunk(BaseModel):
    _id : ObjectId | None = None
    chunk_text : str = Field(..., min_length=1)
    chunk_metadata : dict | None = None
    chunk_order : int = Field(..., ge=0)
    chunk_project_id : ObjectId = Field(..., min_length=1)
     
    
    
    class Config:
            model_config = ConfigDict(
                arbitrary_types_allowed = True)
            
    