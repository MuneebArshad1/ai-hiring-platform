export interface RankingEntry {
  rank: number;
  candidate: string;
  overall_score: number;
  recommendation: string;
}

export interface CandidateResult {
  candidate: string;
  profile: Record<string, unknown>;
  skills: Record<string, unknown>;
  interview_questions: Record<string, unknown>;
  scoring: Record<string, unknown>;
  overall_score: number;
  recommendation: string;
}

export interface RankResponse {
  job_description_preview: string;
  candidates: CandidateResult[];
  ranking: RankingEntry[];
  pipeline_mode?: string;
}

export interface OllamaStatus {
  ok: boolean;
  model: string;
  message: string;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch("/api/health");
    return res.ok;
  } catch {
    return false;
  }
}

export async function checkOllama(): Promise<OllamaStatus> {
  try {
    const res = await fetch("/api/ollama-status");
    if (res.status === 404) {
      return {
        ok: false,
        model: "unknown",
        message:
          "Backend is old or wrong port. Restart backend on port 8000 with latest code.",
      };
    }
    if (!res.ok) {
      const text = await res.text();
      return {
        ok: false,
        model: "unknown",
        message: parseErrorBody(text),
      };
    }
    return res.json();
  } catch {
    return {
      ok: false,
      model: "unknown",
      message:
        "Cannot call /api/ollama-status. Backend must run on http://127.0.0.1:8001",
    };
  }
}

function parseErrorBody(text: string): string {
  try {
    const data = JSON.parse(text) as {
      detail?: string;
      message?: string;
    };
    if (typeof data.detail === "string") {
      return data.detail;
    }
    if (typeof data.message === "string") {
      return data.message;
    }
  } catch {
    /* plain text */
  }
  return text || "Request failed";
}

export async function rankCandidates(
  jdFile: File,
  resumeFiles: File[],
): Promise<RankResponse> {
  const form = new FormData();
  form.append("jd_file", jdFile);
  for (const file of resumeFiles) {
    form.append("resumes", file);
  }

  const res = await fetch("/api/rank-candidates", {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const detail = await res.text();
    throw new Error(parseErrorBody(detail));
  }

  return res.json();
}
