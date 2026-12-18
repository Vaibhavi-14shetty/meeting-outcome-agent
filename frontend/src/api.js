
import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const API = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Gemini meeting extraction — existing functionality.
export async function extractMeetingData(transcript) {
  const response = await API.post("/extract/tasks", { transcript });
  return response.data;
}

// Read uploaded TXT, MD, PDF, or DOCX transcripts.
export async function readTranscriptFile(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await API.post("/extract/read-file", formData, {
    headers: { "Content-Type": undefined },
    timeout: 30000,
  });

  return response.data;
}

// Retrieve tasks stored in PostgreSQL.
export async function fetchTasks() {
  const response = await API.get("/tasks");
  return response.data.tasks;
}

// Save extracted tasks to PostgreSQL.
export async function saveTasks(tasks) {
  const response = await API.post("/tasks/bulk", { tasks });
  return response.data.tasks;
}

// Update a task's status in PostgreSQL.
export async function updateTaskStatusRequest(id, status) {
  const response = await API.patch(
    `/tasks/${encodeURIComponent(id)}`,
    { status }
  );

  return response.data.task;
}

// Delete a task from PostgreSQL.
export async function deleteTaskRequest(id) {
  const response = await API.delete(
    `/tasks/${encodeURIComponent(id)}`
  );

  return response.data;
}

// Clear all tasks from PostgreSQL.
export async function clearTasksRequest() {
  const response = await API.delete("/tasks");
  return response.data;
}

export function getApiError(error) {
  if (error?.response) {
    const detail = error.response.data?.detail;

    if (typeof detail === "string" && detail.trim()) {
      return detail;
    }

    return `Request failed with status ${error.response.status}.`;
  }

  if (error?.code === "ECONNABORTED") {
    return "The request timed out. Try a shorter transcript or check the backend.";
  }

  return `Cannot connect to the backend at ${API_BASE_URL}. Check that FastAPI is running.`;
}
