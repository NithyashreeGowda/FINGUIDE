const BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const TOKEN_KEY = "finguide_token";

// Token lives in memory only, so a page refresh logs the user out.
localStorage.removeItem(TOKEN_KEY); // clear any old saved login
export const getToken = () => window.__finguideToken || null;
export const setToken = (t) => { window.__finguideToken = t; };
export const clearToken = () => { window.__finguideToken = null; };
export const checkProfile = (body) => request("/profile/check", { method: "POST", body });

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = "GET", body } = {}) {
  const token = getToken();
  let res;
  try {
    res = await fetch(`${BASE}${path}`, {
      method,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("Can't reach the server. Is the backend running?", 0);
  }

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = data?.detail;
    const msg = Array.isArray(detail)
      ? detail.map((d) => `${d.loc?.slice(-1)[0]}: ${d.msg}`).join(", ")
      : detail;
    throw new ApiError(msg || `Request failed (${res.status})`, res.status);
  }
  return data;
}

export const signup = (body) => request("/auth/signup", { method: "POST", body });
export const login = (body) => request("/auth/login", { method: "POST", body });
export const fetchMe = () => request("/auth/me");
export const changePassword = (body) => request("/auth/password", { method: "PUT", body });

export async function fetchProfile() {
  try {
    return await request("/profile");
  } catch (e) {
    if (e.status === 404) return null;
    throw e;
  }
}
export const createProfile = (body) => request("/profile", { method: "POST", body });
export const updateProfile = (body) => request("/profile", { method: "PUT", body });
export const updateMe = (body) => request("/auth/me", { method: "PUT", body });
export const fetchSettings = () => request("/settings");
export const saveSettings = (body) => request("/settings", { method: "PUT", body });
export const listConversations = () => request("/conversations");
export const getConversation = (id) => request(`/conversations/${id}`);
export const createConversation = (message) => request("/conversations", { method: "POST", body: { message } });
export const addMessage = (id, message) => request(`/conversations/${id}/messages`, { method: "POST", body: message });
export const renameConversation = (id, title) => request(`/conversations/${id}`, { method: "PUT", body: { title } });
export const deleteConversation = (id) => request(`/conversations/${id}`, { method: "DELETE" });
export const verifySignup = (body) => request("/auth/verify-signup", { method: "POST", body });
export const resendOtp = (body) => request("/auth/resend-otp", { method: "POST", body });
export const forgotPassword = (body) => request("/auth/forgot-password", { method: "POST", body });
export const resetPassword = (body) => request("/auth/reset-password", { method: "POST", body });
export async function fetchNews({ category, region, limit = 60 } = {}) {
  const p = new URLSearchParams({ limit });
  if (category && category !== "All") p.set("category", category);
  if (region && region !== "All") p.set("region", region);
  const res = await fetch(`${API_BASE}/api/news?${p}`);
  if (!res.ok) throw new Error("Could not load news.");
  return res.json();
}
const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
export async function fetchInsights() {
  const res = await fetch(`${API_BASE}/api/insights`);
  if (!res.ok) throw new Error("Could not load market data.");
  return res.json();
}
// ---- History feature endpoints ----

export const getHistorySummary = (id, refresh = false) =>
  request(
    `/history-tools/summary/${encodeURIComponent(id)}${refresh ? "?refresh=true" : ""}`
  );

export const saveHistorySummary = (id, summary) =>
  request(
    `/history-tools/summary/${encodeURIComponent(id)}`,
    {
      method: "PUT",
      body: summary,
    }
  );
export const createReceipt = (body) => request("/receipts", { method: "POST", body });
export const listReceipts = (fresh = false) => request(`/receipts${fresh ? "?fresh=true" : ""}`);
export const getScorecard = (fresh = false) => request(`/receipts/scorecard${fresh ? "?fresh=true" : ""}`);
export const getReceiptHistory = (id, range = "ALL", fresh = false, compare = []) =>
  request(
    `/receipts/${encodeURIComponent(id)}/history?range=${range}${fresh ? "&fresh=true" : ""}${
      compare.length ? `&compare=${encodeURIComponent(compare.join(","))}` : ""
    }`
  );
export const getReceiptInsight = (id, range = "ALL") =>
  request(`/receipts/${encodeURIComponent(id)}/insight?range=${range}`);

export const getKnowledgeMap = () =>
  request("/history-tools/knowledge-map");
export const getHistoryPreviews = () =>
  request("/history-tools/previews");

export async function downloadHistoryExport({
  scope = "all",
  format = "pdf",
  conversationId = null,
} = {}) {
  const params = new URLSearchParams({ scope, format });

  if (conversationId) {
    params.set("conversation_id", conversationId);
  }

  const token = getToken();

  let response;

  try {
    response = await fetch(
      `${BASE}/history-tools/export?${params.toString()}`,
      {
        headers: token
          ? { Authorization: `Bearer ${token}` }
          : {},
      }
    );
  } catch {
    throw new ApiError(
      "Can't reach the server. Is the backend running?",
      0
    );
  }

  if (!response.ok) {
    const data = await response.json().catch(() => null);

    throw new ApiError(
      data?.detail || `Export failed (${response.status})`,
      response.status
    );
  }

  return response.blob();
}
export const evaluateDecision = (query,option = {}) =>
  request("/api/decision/evaluate", {
    method: "POST",
    body: { query,...option },
  });
