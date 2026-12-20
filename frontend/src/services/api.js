/**
 * API Service Layer for AI Content Factory
 * Centralizes all fetch calls to the backend.
 */

const API_BASE = import.meta.env.VITE_API_BASE || "";

class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.data = data;
  }
}

async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  const config = {
    ...options,
    headers,
  };

  try {
    const response = await fetch(url, config);
    const contentType = response.headers.get("content-type") || "";
    const isJson = contentType.includes("application/json");

    if (!response.ok) {
      const errorData = isJson ? await response.json() : await response.text();
      throw new ApiError(
        errorData?.message || `Request failed with status ${response.status}`,
        response.status,
        errorData
      );
    }

    if (isJson) {
      return await response.json();
    }

    return await response.text();
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError(
      error.message || "Network request failed",
      0,
      null
    );
  }
}

const api = {
  // Projects
  getProjects: () => request("/api/projects"),
  createProject: (data) =>
    request("/api/projects", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getProject: (id) => request(`/api/projects/${id}`),
  updateProject: (id, data) =>
    request(`/api/projects/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  getProjectTasks: (id) => request(`/api/projects/${id}/tasks`),

  // Research
  research: (data) =>
    request("/research/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getNiches: () => request("/research/niches"),

  // Verification
  verify: (data) =>
    request("/verify/", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  // Script Writer
  scriptWriter: (data) =>
    request("/script-writer/", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  // Translation
  translate: (data) =>
    request("/translate/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getLanguages: () => request("/translate/languages"),

  // Video
  videoProduction: (data) =>
    request("/video/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getVideoFormats: () => request("/video/formats"),

  // Audio
  audioGeneration: (data) =>
    request("/audio/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getVoices: (language) =>
    request(`/audio/voices${language ? `?language=${language}` : ""}`),

  // Quality Control
  qualityControl: (data) =>
    request("/quality/", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  // Approval
  requestApproval: (data) =>
    request("/approval/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  approveContent: (data) =>
    request("/approval/approve", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  rejectContent: (data) =>
    request("/approval/reject", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  // Publishing
  publishContent: (data) =>
    request("/publish/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getPublishingPlatforms: () => request("/publish/platforms"),
  getOAuthUrl: (platform, redirectUri) =>
    request("/publish/auth", {
      method: "POST",
      body: JSON.stringify({ platform, redirect_uri: redirectUri }),
    }),
  setOAuthToken: (platform, token) =>
    request(
      `/publish/oauth/token?platform=${encodeURIComponent(platform)}&token=${encodeURIComponent(token)}`,
      { method: "POST" }
    ),

  // Analytics
  collectAnalytics: (data) =>
    request("/analytics/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getProjectAnalytics: (projectId) =>
    request(`/analytics/${encodeURIComponent(projectId)}`),
  getAllAnalytics: () => request("/analytics/"),

  // Health & Status
  health: () => request("/health"),
  getStatus: () => request("/api/status"),
};

export { api, ApiError };
