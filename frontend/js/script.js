// 공통 헬퍼

const API_BASE = "http://localhost:8001/api/v1";
const BACKEND_ORIGIN = "http://localhost:8001";

function goPage(page) {
  window.location.href = page;
}

// ─── 인증 토큰/유저 ───────────────────────────────────────

function saveAuth(token, role) {
  localStorage.setItem("auth_token", token);
  localStorage.setItem("auth_role", role);
}

function getAuthToken() {
  return localStorage.getItem("auth_token");
}

function getAuthRole() {
  return localStorage.getItem("auth_role");
}

function getCurrentUserId() {
  const v = localStorage.getItem("auth_user_id");
  return v ? Number(v) : null;
}

function setCurrentUserId(id) {
  if (id != null) localStorage.setItem("auth_user_id", String(id));
}

function getCurrentUserName() {
  return localStorage.getItem("auth_user_name") || "";
}

function clearAuth() {
  localStorage.removeItem("auth_token");
  localStorage.removeItem("auth_role");
  localStorage.removeItem("auth_user_id");
  localStorage.removeItem("auth_user_name");
}

function authHeaders() {
  const t = getAuthToken();
  return t ? { Authorization: `Bearer ${t}` } : {};
}

/**
 * 로그인 직후 호출. /auth/me로 본인의 id/이름을 가져와 저장.
 */
async function fetchAndCacheCurrentUser() {
  try {
    const res = await fetch(`${API_BASE}/auth/me`, { headers: authHeaders() });
    if (!res.ok) return null;
    const me = await res.json();
    setCurrentUserId(me.id);
    if (me.name) localStorage.setItem("auth_user_name", me.name);
    return me;
  } catch (e) {
    return null;
  }
}

/**
 * 페이지 보호: 로그인 안 했으면 로그인 페이지로 이동.
 * requiredRole: "user" | "hospital" | "admin" | undefined(아무거나)
 */
function requireLogin(requiredRole) {
  const t = getAuthToken();
  if (!t) {
    alert("로그인이 필요합니다.");
    goPage(requiredRole === "hospital" ? "hospital_login.html" : "user_login.html");
    return false;
  }
  if (requiredRole && getAuthRole() !== requiredRole) {
    alert("접근 권한이 없습니다.");
    goPage("index.html");
    return false;
  }
  return true;
}

function logout() {
  clearAuth();
  goPage("index.html");
}

// ─── API 호출 헬퍼 ────────────────────────────────────────

async function getJson(url) {
  const res = await fetch(url, { headers: authHeaders() });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

async function postJson(url, payload, statusEl, onSuccess) {
  if (statusEl) statusEl.innerHTML = '<span style="color:#4f7cff; font-weight:bold;">처리 중...</span>';
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    if (statusEl) {
      statusEl.innerHTML = `<span style="color:#106b40; font-weight:bold;">${escapeHtml(
        data.message || "성공"
      )}</span>`;
    }
    if (onSuccess) onSuccess(data);
    return data;
  } catch (e) {
    if (statusEl) {
      statusEl.innerHTML = `<span style="color:#c0392b; font-weight:bold;">실패: ${escapeHtml(
        e.message
      )}</span>`;
    }
    throw e;
  }
}

async function patchJson(url, payload = {}) {
  const res = await fetch(url, {
    method: "PATCH",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify(payload),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

async function delJson(url) {
  const res = await fetch(url, { method: "DELETE", headers: authHeaders() });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

/** 파일을 업로드하고 응답의 file_path를 반환. */
async function uploadFile(uploadUrl, file) {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch(uploadUrl, {
    method: "POST",
    headers: authHeaders(),
    body: fd,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

// ─── HTML 유틸 ────────────────────────────────────────────

function escapeHtml(s) {
  if (s == null) return "";
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatDate(d) {
  if (!d) return "-";
  return String(d).slice(0, 10);
}
