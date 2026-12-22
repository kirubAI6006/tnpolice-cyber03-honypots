import { demoApi } from "./demoMockApi";

const API = "/api/v1";

function isStaticHosting(): boolean {
  const host = window.location.hostname;
  return host.endsWith("github.io") || window.location.protocol === "file:";
}

export async function api<T>(path: string, userId: string, opts: RequestInit = {}): Promise<T> {
  if (isStaticHosting()) {
    return demoApi<T>(path, userId, opts);
  }
  try {
    const res = await fetch(`${API}${path}`, {
      ...opts,
      headers: {
        "Content-Type": "application/json",
        "X-Dev-User": userId,
        ...(opts.headers || {}),
      },
    });
    const ct = res.headers.get("content-type") || "";
    if (res.status === 404 && !ct.includes("application/json")) {
      return demoApi<T>(path, userId, opts);
    }
    if (!res.ok) {
      const body = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(body.detail || `HTTP ${res.status}`);
    }
    return res.json();
  } catch (err: any) {
    if (err instanceof TypeError) {
      return demoApi<T>(path, userId, opts);
    }
    throw err;
  }
}
