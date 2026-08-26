import { getAccessToken } from "./supabase";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/* -------------------------------------------------------------------------- */
/*                                  Interfaces                                */
/* -------------------------------------------------------------------------- */

export interface Analysis {
  id: string;
  product_name: string;
  category: string;
  description?: string;
  image_url?: string;
  cost_price?: number;

  recommended_price: number;
  price_floor?: number;
  price_ceiling?: number;

  market_position: string;
  confidence?: string;
  rationale?: string;

  competitor_prices?: any[];

  is_saved: boolean;
  created_at: string;
}

export interface Profile {
  first_name: string;
  last_name?: string;
  credits_used: number;
  credits_limit: number;
  plan: string;
}

/* -------------------------------------------------------------------------- */
/*                               Base API Request                             */
/* -------------------------------------------------------------------------- */

async function apiRequest<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = await getAccessToken();

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token
        ? {
            Authorization: `Bearer ${token}`,
          }
        : {}),
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({
      detail: "Request failed",
    }));

    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

/* -------------------------------------------------------------------------- */
/*                                   Users                                    */
/* -------------------------------------------------------------------------- */

export async function getMyProfile(): Promise<Profile> {
  return apiRequest<Profile>("/api/v1/users/me");
}

export async function updateMyProfile(data: {
  first_name?: string;
  last_name?: string;
}): Promise<Profile> {
  return apiRequest<Profile>("/api/v1/users/me", {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

/* -------------------------------------------------------------------------- */
/*                                 Analyses                                   */
/* -------------------------------------------------------------------------- */

export async function createAnalysis(data: {
  product_name: string;
  category: string;
  description?: string;
  cost_price?: number;
  image_url?: string;
}) {
  return apiRequest("/api/v1/analyses/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function listAnalyses(
  page = 1
): Promise<Analysis[]> {
  return apiRequest<Analysis[]>(
    `/api/v1/analyses/?page=${page}`
  );
}

/* ---------------- Dashboard APIs ---------------- */

export async function getRecentAnalyses(): Promise<Analysis[]> {
  return apiRequest<Analysis[]>(
    "/api/v1/analyses/?limit=2"
  );
}

export async function getDashboardSavedAnalyses(): Promise<Analysis[]> {
  return apiRequest<Analysis[]>(
    "/api/v1/analyses/?saved_only=true&limit=2"
  );
}

/* -------------------------------------------------------------------------- */
/*                            Full History APIs                               */
/* -------------------------------------------------------------------------- */

/**
 * Fetch all analyses for the History page
 */
export async function getAllAnalyses(): Promise<Analysis[]> {
  return apiRequest<Analysis[]>(
    "/api/v1/analyses/?limit=100"
  );
}

/**
 * Fetch all saved analyses for the Saved page
 */
export async function getAllSavedAnalyses(): Promise<Analysis[]> {
  return apiRequest<Analysis[]>(
    "/api/v1/analyses/?saved_only=true&limit=100"
  );
}

/* -------------------------------------------------------------------------- */
/*                              Single Analysis                               */
/* -------------------------------------------------------------------------- */

export async function getAnalysis(
  id: string
): Promise<Analysis> {
  return apiRequest<Analysis>(
    `/api/v1/analyses/${id}`
  );
}

/* -------------------------------------------------------------------------- */
/*                              Save / Unsave                                 */
/* -------------------------------------------------------------------------- */

export async function toggleSaveAnalysis(
  id: string
): Promise<{
  id: string;
  is_saved: boolean;
}> {
  return apiRequest<{
    id: string;
    is_saved: boolean;
  }>(
    `/api/v1/analyses/${id}/save`,
    {
      method: "PATCH",
    }
  );
}

/* -------------------------------------------------------------------------- */
/*                           Image Identification                             */
/* -------------------------------------------------------------------------- */

export async function identifyImage(
  imageUrl: string
): Promise<{
  product_name: string;
  category: string;
  description: string;
}> {
  return apiRequest<{
    product_name: string;
    category: string;
    description: string;
  }>(
    `/api/v1/analyses/identify-image?image_url=${encodeURIComponent(
      imageUrl
    )}`,
    {
      method: "POST",
    }
  );
}