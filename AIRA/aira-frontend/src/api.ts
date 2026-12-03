
/// <reference types="vite/client" />

import type {
  TokenResponse,
  Incident,
  ApplicationLog,
  Deployment,
  ServiceHealth,
  InvestigationSummary,
  InvestigationResult,
  InvestigationDetail,
} from "./types";

const BASE = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");
const TOKEN_KEY = "aira_access_token";

// Token management

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

// Common API request handler

async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  const token = getToken();

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${BASE}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    clearToken();
    window.dispatchEvent(new Event("aira:unauthorized"));
    throw new Error("Session expired. Please sign in again.");
  }

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `API request failed: ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

function incidentPath(id: string): string {
  return `/api/v1/incidents/${encodeURIComponent(id)}`;
}

function toArray<T>(value: unknown): T[] {
  if (Array.isArray(value)) return value as T[];

  if (value && typeof value === "object") {
    const data = value as Record<string, unknown>;

    for (const key of ["items", "results", "data"]) {
      if (Array.isArray(data[key])) return data[key] as T[];
    }
  }

  return [];
}

// Authentication

export async function login(
  username: string,
  password: string,
): Promise<TokenResponse> {
  const form = new URLSearchParams();
  form.set("username", username);
  form.set("password", password);

  const response = await fetch(`${BASE}/api/v1/auth/token`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: form.toString(),
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || "Login failed.");
  }

  const result = (await response.json()) as TokenResponse;

  if (!result.access_token) {
    throw new Error("Authentication response did not contain an access token.");
  }

  localStorage.setItem(TOKEN_KEY, result.access_token);
  return result;
}

// Backend health

export async function getHealth(): Promise<unknown> {
  return request<unknown>("/health");
}

// Incident details

export async function getIncident(id: string): Promise<Incident> {
  return request<Incident>(incidentPath(id));
}

// Application logs

export async function getLogs(id: string): Promise<ApplicationLog[]> {
  const result = await request<unknown>(`${incidentPath(id)}/logs`);
  return toArray<ApplicationLog>(result);
}

// Deployments

export async function getDeployments(id: string): Promise<Deployment[]> {
  const result = await request<unknown>(`${incidentPath(id)}/deployments`);
  return toArray<Deployment>(result);
}

// Service health

export async function getServiceHealth(id: string): Promise<ServiceHealth[]> {
  const result = await request<unknown>(`${incidentPath(id)}/health`);
  return toArray<ServiceHealth>(result);
}

// Investigation history

export async function getHistory(id: string): Promise<InvestigationSummary[]> {
  const result = await request<unknown>(
    `${incidentPath(id)}/investigations`,
  );
  return toArray<InvestigationSummary>(result);
}

// Start an AI investigation

export async function startInvestigation(
  id: string,
): Promise<InvestigationResult> {
  return request<InvestigationResult>("/api/v1/investigations", {
    method: "POST",
    body: JSON.stringify({
      incident_id: id,
      mode: "STANDARD",
    }),
  });
}

// Retrieve a saved investigation

export async function getInvestigation(
  id: string,
): Promise<InvestigationDetail> {
  return request<InvestigationDetail>(
    `/api/v1/investigations/${encodeURIComponent(id)}`,
  );
}
