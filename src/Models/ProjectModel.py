from .BaseDataModel import BaseDataModel
from .db_schemes.project import Project
from .enums.DataBaseEnum import DataBaseEnum


class ProjectModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client)
        self.collection = self.db_client[DataBaseEnum.PROJECTS_COLLECTION.value]
        
    async def create_project(self,project:Project):
        result = await self.collection.insert_one(project.model_dump(by_alias=True,exclude_none=True))
        
        project.id = result.inserted_id 
        return project
    
    
    async def get_project_or_create_one(self,project_id:str):
        record = await self.collection.find_one({"project_id": project_id})
        
        if record is None:
            new_project = Project(project_id=project_id)
            project = await self.create_project(new_project)
            return project
        
        return Project(**record)
    
    async def get_all_projects(self,page :int = 1 , page_size :int = 10):
        
        #count the total number of Documents in the collection
        total_documents =  await self.collection.count_documents({})
        
        # calculate total number of pages based on the page size
        total_pages = total_documents  // page_size
        if total_documents % page_size != 0:
            total_pages += 1
        curser =  self.collection.find().sort("_id",1).skip((page - 1) * page_size).limit(page_size)
        
        projects = []
        async for document in curser:
            projects.append(Project(**document))

        return projects,total_pages
