const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "/api";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${body || res.statusText}`);
  }
  return res.json() as Promise<T>;
}

export type Project = {
  id: string;
  name: string;
  brief_text: string;
  brand_id: string | null;
  status: string;
  created_at: string;
};

export type Brand = {
  id: string;
  name: string;
  profile: Record<string, unknown>;
  created_at?: string;
};

export type Asset = {
  id: string;
  kind: "video" | "image";
  filename: string;
  local_path?: string;
  url?: string;
};

export type Shot = {
  shot_id: string;
  start_s: number;
  end_s: number;
  source: "user_upload" | "ai_generated" | "stock" | "text_only";
  source_ref: string;
  caption: string | null;
  caption_style: string;
  transition_in: string;
  voiceover: string | null;
  notes: string | null;
};

export type EDL = {
  edl_id: string;
  campaign_name: string;
  duration_s: number;
  aspect_ratio: string;
  shots: Shot[];
  audio_tracks: Array<{ kind: string; source_ref: string; start_s: number; volume_db: number }>;
  captions_font: string;
  captions_color: string;
  brand_colors: string[];
};

export type Job = {
  id: string;
  project_id: string;
  kind: string;
  status: "queued" | "running" | "done" | "failed";
  master_url: string | null;
  variant_urls: string[];
  cost_inr: number;
  elapsed_s: number;
  error_message: string | null;
  edl: EDL | null;
  created_at: string;
  updated_at: string;
};

export const api = {
  health: () => req<{ ok: boolean }>("/health"),

  listProjects: () => req<Project[]>("/projects"),
  getProject: (id: string) => req<Project>(`/projects/${id}`),
  createProject: (body: { name: string; brief_text: string; brand_id?: string | null }) =>
    req<Project>("/projects", { method: "POST", body: JSON.stringify(body) }),

  listBrands: () => req<Brand[]>("/projects/brands"),
  createBrand: (body: { name: string; profile: Record<string, unknown> }) =>
    req<Brand>("/projects/brands", { method: "POST", body: JSON.stringify(body) }),

  listAssets: (projectId: string) => req<Asset[]>(`/assets?project_id=${projectId}`),

  uploadAsset: async (projectId: string, file: File) => {
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${API_BASE}/assets/upload?project_id=${projectId}`, {
      method: "POST",
      body: form,
    });
    if (!res.ok) throw new Error(await res.text());
    return (await res.json()) as Asset;
  },

  parseBrief: (text: string) =>
    req<Record<string, unknown>>("/brief/parse", {
      method: "POST",
      body: JSON.stringify({ text }),
    }),

  createJob: (project_id: string, include_variants = true) =>
    req<Job>("/jobs", {
      method: "POST",
      body: JSON.stringify({ project_id, include_variants }),
    }),

  getJob: (id: string) => req<Job>(`/jobs/${id}`),
  listJobs: (project_id?: string) =>
    req<Job[]>(project_id ? `/jobs?project_id=${project_id}` : "/jobs"),

  fileUrl: (path: string | null | undefined): string | undefined => {
    if (!path) return undefined;
    if (path.startsWith("http")) return path;
    return `${API_BASE}${path}`;
  },
};

export function cx(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(" ");
}
