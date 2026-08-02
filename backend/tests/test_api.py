import io
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data

def test_upload_and_query_flow():
    csv_content = b"order_id,date,region,category,revenue,profit\n1,2026-01-01,North,Electronics,1000,200\n2,2026-01-02,South,Furniture,500,50\n3,2026-01-03,North,Electronics,800,160\n"
    
    # 1. Upload CSV
    response = client.post(
        "/api/datasets/upload",
        files={"file": ("sample.csv", io.BytesIO(csv_content), "text/csv")}
    )
    assert response.status_code == 201
    profile = response.json()
    dataset_id = profile["dataset_id"]
    assert dataset_id is not None
    assert profile["row_count"] == 3

    # 2. Get Profile
    prof_resp = client.get(f"/api/datasets/{dataset_id}/profile")
    assert prof_resp.status_code == 200

    # 3. Query Dataset
    query_resp = client.post(
        f"/api/datasets/{dataset_id}/query",
        json={"question": "Which region generated the highest revenue?"}
    )
    assert query_resp.status_code == 200
    q_data = query_resp.json()
    assert q_data["verification"]["status"] == "VERIFIED"
    assert "North" in q_data["answer"]
    assert len(q_data["evidence"]["data"]) > 0

    # 4. Delete Dataset
    del_resp = client.delete(f"/api/datasets/{dataset_id}")
    assert del_resp.status_code == 200
