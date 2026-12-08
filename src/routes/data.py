from email import message
from Models.db_schemes import project
from fastapi import APIRouter,Depends,UploadFile,File,status,Request
from fastapi.responses import JSONResponse
import os
from helpers.config import Settings, get_settings 
from controllers import DataController , ProjectController,ProcessController
from Models import ResponseSignal
import aiofiles
import logging
from .schemes.data import ProcessRequest
from Models.ProjectModel import ProjectModel
from Models.ChunkModel import ChunkModel
from  Models.db_schemes import DataChunk

logger = logging.getLogger("uvicorn.error")


data_router  = APIRouter(
    prefix="/api/v1/data",
    tags = ["api_v1","data"]
)


@data_router.post("/upload/{project_id}")
async def upload_data(request: Request,project_id: str,file:UploadFile,
                      app_settings: Settings = Depends(get_settings)):
    
    project_model = ProjectModel(db_client=request.app.state.db_client)
    
    project = await project_model.get_project_or_create_one(project_id=project_id)
    
    data_controller = DataController() 
    
    # validate file preperities
    isvalid , result_signal = data_controller.validate_uploaded_file(file=file)
    
    if not isvalid:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,
                            content={"signal":result_signal})
        
    
    file_path , file_id  = data_controller.generate_unique_filepath(orig_filename=file.filename,project_id=project_id) 
    
    try:
        async with aiofiles.open(file_path, "xb") as f:
            while chunk  :=await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        logger.error(f"Error occurred while uploading file: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            content={"signal":ResponseSignal.FILE_UPLOADED_FAILED.value})
        
    return JSONResponse(content={
        "signal":ResponseSignal.FILE_UPLOADED_SUCCESSFULLY.value,
        "file_id": file_id
        })

@data_router.post("/process/{project_id}")
async def process_endpiont(request: Request,project_id:str , process_request :ProcessRequest):
    
    file_id = process_request.file_id
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset
    
    project_model = ProjectModel(db_client = request.app.state.db_client)
    project = await project_model.get_project_or_create_one(project_id=project_id)
    
    
            
    process_controller = ProcessController(project_id=project_id)
    
    file_content =  process_controller.get_file_content(file_id=file_id)

    file_chunks = process_controller.process_file_content(file_content=file_content,file_id=file_id,
                                                    chunk_size=chunk_size,
                                                    overlap_size=overlap_size)
    

    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(status_code= status.HTTP_400_BAD_REQUEST,
                            content={"signal":ResponseSignal.PROCESSING_FAILED.value})

    file_chunks_record = [
        DataChunk(
        chunk_text = chunk.page_content,
            chunk_metadata = chunk.metadata,
            chunk_order = i,
            chunk_project_id = project.id
        )
        for i,chunk in enumerate(file_chunks)
    ]  
    
    chunk_model = ChunkModel(db_client=request.app.state.db_client)
    

    if do_reset == 1:
        await chunk_model.delete_chunk_by_project_id(project_id=project.id)

    no_records = await chunk_model.insert_many_chunks(chunks=file_chunks_record,batch_size=100)
    
    return JSONResponse(content={
        "signal":ResponseSignal.PROCESSING_SUCCESS.value,
        "inserted_chunks ": no_records   })
