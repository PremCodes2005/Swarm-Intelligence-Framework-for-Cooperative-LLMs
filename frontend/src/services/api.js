import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 240000
});

export async function submitQuery(query) {
  const response = await api.post("/query", { query });
  return response.data;
}

export async function submitFeedback(queryId, rating, feedbackText) {
  const response = await api.post("/feedback", {
    query_id: queryId,
    rating,
    feedback_text: feedbackText
  });
  return response.data;
}

export async function getAnalytics() {
  const response = await api.get("/analytics");
  return response.data;
}

export async function getHistory() {
  const response = await api.get("/history");
  return response.data;
}

export async function getQuery(queryId) {
  const response = await api.get(`/query/${queryId}`);
  return response.data;
}
