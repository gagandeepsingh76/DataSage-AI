import { DatasetOverview, QueryResponse } from '@/types';

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

export async function checkBackendHealth(): Promise<{ status: string; llm_provider: string }> {
  try {
    const res = await fetch(`${API_BASE}/health`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Health check failed');
    return await res.json();
  } catch (err) {
    return { status: 'offline', llm_provider: 'none' };
  }
}

export async function uploadDatasetFile(file: File): Promise<DatasetOverview> {
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(`${API_BASE}/api/datasets/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: 'Failed to upload dataset' }));
    throw new Error(errorData.detail || 'Upload failed');
  }

  return await res.json();
}

export async function fetchDatasetProfile(datasetId: string): Promise<DatasetOverview> {
  const res = await fetch(`${API_BASE}/api/datasets/${datasetId}/profile`);
  if (!res.ok) throw new Error('Failed to fetch dataset profile');
  return await res.json();
}

export async function fetchDatasetPreview(datasetId: string, limit: number = 50) {
  const res = await fetch(`${API_BASE}/api/datasets/${datasetId}/preview?limit=${limit}`);
  if (!res.ok) throw new Error('Failed to fetch dataset preview');
  return await res.json();
}

export async function postDatasetQuery(
  datasetId: string,
  question: string,
  history: { role: string; content: string }[] = []
): Promise<QueryResponse> {
  const res = await fetch(`${API_BASE}/api/datasets/${datasetId}/query`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      question,
      conversation_history: history,
    }),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: 'Query execution failed' }));
    throw new Error(errorData.detail || 'Query execution failed');
  }

  return await res.json();
}

export async function deleteDatasetSession(datasetId: string): Promise<void> {
  await fetch(`${API_BASE}/api/datasets/${datasetId}`, { method: 'DELETE' });
}
