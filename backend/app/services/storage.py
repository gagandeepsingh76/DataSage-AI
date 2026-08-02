import uuid
import pandas as pd
from typing import Dict, Optional, Tuple
from app.schemas.profile import DatasetOverview

class DatasetSession:
    def __init__(self, dataset_id: str, filename: str, df: pd.DataFrame, profile: DatasetOverview):
        self.dataset_id = dataset_id
        self.filename = filename
        self.df = df
        self.profile = profile

class DatasetStorage:
    def __init__(self):
        self._sessions: Dict[str, DatasetSession] = {}

    def save_dataset(self, filename: str, df: pd.DataFrame, profile: DatasetOverview) -> str:
        dataset_id = str(uuid.uuid4())[:8]
        profile.dataset_id = dataset_id
        session = DatasetSession(dataset_id=dataset_id, filename=filename, df=df, profile=profile)
        self._sessions[dataset_id] = session
        return dataset_id

    def get_dataset(self, dataset_id: str) -> Optional[DatasetSession]:
        return self._sessions.get(dataset_id)

    def delete_dataset(self, dataset_id: str) -> bool:
        if dataset_id in self._sessions:
            del self._sessions[dataset_id]
            return True
        return False

    def list_datasets(self) -> Dict[str, str]:
        return {dataset_id: session.filename for dataset_id, session in self._sessions.items()}

storage = DatasetStorage()
