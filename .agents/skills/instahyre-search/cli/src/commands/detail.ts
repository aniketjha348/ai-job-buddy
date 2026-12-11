import {
  EMPLOYER_PUBLIC_JOBS_BASE,
  htmlToText,
  jsonFetch,
  writeError,
  type JobDetail,
} from "../helpers.js"

export interface DetailOpts {
  id: string
  format: "json" | "plain"
}

interface ApiJobResponse {
  id: number | string
  title?: string | null
  candidate_title?: string | null
  locations?: string | null
  public_url?: string | null
  employer?: { company_name?: string | null } | null
  keywords?: string[] | null
}

/** Accept a numeric job id or a full public posting URL. */
function normalize(input: string): { id: string; url: string | null } | null {
  const trimmed = input.trim()
  const urlMatch = trimmed.match(/instahyre\.com\/job-(\d+)/)
  if (urlMatch) return { id: urlMatch[1], url: trimmed.split("?")[0] }
  if (/^https?:\/\//.test(trimmed)) return { id: trimmed, url: trimmed.split("?")[0] }
  const bare = trimmed.match(/^(\d+)$/)
  if (bare) return { id: bare[1], url: null }
  return null
}

export async function runDetail(opts: DetailOpts): Promise<number> {
  const norm = normalize(opts.id)
  if (!norm) {
    writeError(`Could not parse a job id or URL from "${opts.id}"`, "BAD_ID")
    return 1
  }
  interface EmployerPublicJob {
    id: number | string
    title?: string | null
    candidate_title?: string | null
    locations?: string[] | string | null
    hiring_company_name?: string | null
    keywords?: string[] | null
    description?: string | null
    opportunity_url?: string | null
    sourced_apply_url?: string | null
  }

  try {
    if (!/^\d+$/.test(norm.id)) {
      writeError("detail requires a numeric job id or Instahyre posting URL", "BAD_ID")
      return 1
    }

    const data = await jsonFetch<EmployerPublicJob>(`${EMPLOYER_PUBLIC_JOBS_BASE}/${norm.id}`)
    if (!data) {
      writeError("Job not found", "NOT_FOUND")
      return 1
    }

    const locations = Array.isArray(data.locations)
      ? data.locations.join(", ")
      : (data.locations || null)
    const cleanLocation = locations
      ? locations.split(",").map((s) => s.trim()).filter(Boolean).join(", ") || null
      : null
    const publicUrl = data.opportunity_url
      ? (data.opportunity_url.startsWith("http")
          ? data.opportunity_url
          : `https://www.instahyre.com${data.opportunity_url}`)
      : (norm.url || `https://www.instahyre.com/job-${data.id}`)

    const job: JobDetail = {
      id: String(data.id),
      title: (data.title || data.candidate_title || "(untitled)").trim(),
      company: data.hiring_company_name?.trim() || null,
      location: cleanLocation,
      date: null,
      url: publicUrl,
      keywords: Array.isArray(data.keywords) ? data.keywords : [],
      description: data.description ? htmlToText(data.description) || null : null,
      employmentType: null,
      applyUrl: data.sourced_apply_url || publicUrl,
    }

    if (opts.format === "plain") {
      const lines = [
        job.title,
        `${job.company || "—"} · ${job.location || "—"}`,
        "",
        job.employmentType ? `Employment: ${job.employmentType}` : "",
        job.date ? `Posted: ${job.date}` : "",
        job.keywords.length ? `Skills: ${job.keywords.join(", ")}` : "",
        "",
        job.description || "(no description)",
        "",
        `URL: ${job.url}`,
        job.applyUrl ? `Apply: ${job.applyUrl}` : "",
      ].filter((l) => l !== "")
      process.stdout.write(lines.join("\n") + "\n")
    } else {
      process.stdout.write(JSON.stringify(job, null, 2) + "\n")
    }
    return 0
  } catch (e) {
    writeError(e instanceof Error ? e.message : String(e), "DETAIL_FAILED")
    return 1
  }
}
