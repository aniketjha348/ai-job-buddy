import {
  API_BASE,
  PAGE_SIZE,
  jsonFetch,
  parseSearch,
  writeError,
  type ApiSearchResponse,
  type JobCard,
} from "../helpers.js"

export interface SearchOpts {
  query?: string
  location?: string
  jobage: number // accepted for interface parity; unsupported by the portal
  page: number
  limit?: number
  format: "json" | "table" | "plain"
}

const LOCATION_ALIASES: Record<string, string[]> = {
  "delhi ncr": ["Delhi", "Noida", "Gurgaon"],
  "delhi/ncr": ["Delhi", "Noida", "Gurgaon"],
  ncr: ["Delhi", "Noida", "Gurgaon"],
  "new delhi": ["Delhi"],
  delhi: ["Delhi"],
  gurugram: ["Gurgaon"],
  gurgaon: ["Gurgaon"],
  noida: ["Noida"],
  remote: ["Work From Home"],
  wfh: ["Work From Home"],
  "work from home": ["Work From Home"],
  india: ["Anywhere in India"],
  "anywhere in india": ["Anywhere in India"],
  bengaluru: ["Bangalore"],
  bangalore: ["Bangalore"],
  bombay: ["Mumbai"],
  mumbai: ["Mumbai"],
  pune: ["Pune"],
  hyderabad: ["Hyderabad"],
  chennai: ["Chennai"],
}

export function resolveLocations(raw: string): string[] {
  const parts = raw.split(",").map((s) => s.trim()).filter(Boolean)
  const out: string[] = []
  for (const part of parts) {
    const mapped = LOCATION_ALIASES[part.toLowerCase()]
    if (mapped) {
      out.push(...mapped)
    } else {
      out.push(part)
    }
  }
  return [...new Set(out)]
}

export function buildUrl(opts: SearchOpts): string {
  const params = new URLSearchParams()
  if (opts.query) params.set("skills", opts.query)
  if (opts.location) {
    for (const loc of resolveLocations(opts.location)) {
      params.append("jobLocations", loc)
    }
  }
  params.set("offset", String((opts.page - 1) * PAGE_SIZE))
  return `${API_BASE}/?${params.toString()}`
}

function renderTable(cards: JobCard[]): string {
  if (cards.length === 0) return "No results."
  const rows = cards.map((c) => {
    const id = (c.id || "").padEnd(8)
    const title = (c.title || "").slice(0, 40).padEnd(40)
    const company = (c.company || "—").slice(0, 24).padEnd(24)
    const loc = (c.location || "—").slice(0, 28).padEnd(28)
    return `${id} ${title} ${company} ${loc}`
  })
  const header =
    "ID".padEnd(8) +
    " " +
    "TITLE".padEnd(40) +
    " " +
    "COMPANY".padEnd(24) +
    " " +
    "LOCATION".padEnd(28)
  return [header, "-".repeat(header.length), ...rows].join("\n")
}

export async function runSearch(opts: SearchOpts): Promise<number> {
  try {
    const data = await jsonFetch<ApiSearchResponse>(buildUrl(opts))
    let cards = data ? parseSearch(data) : []
    if (opts.limit && opts.limit > 0) cards = cards.slice(0, opts.limit)

    if (opts.format === "table") {
      process.stdout.write(renderTable(cards) + "\n")
    } else if (opts.format === "plain") {
      process.stdout.write(
        cards
          .map(
            (c) =>
              `${c.title}\n  ${c.company || "—"} · ${c.location || "—"}\n  id: ${c.id}\n  ${c.url}`,
          )
          .join("\n\n") + "\n",
      )
    } else {
      process.stdout.write(
        JSON.stringify(
          { meta: { count: cards.length, page: opts.page }, results: cards },
          null,
          2,
        ) + "\n",
      )
    }
    return 0
  } catch (e) {
    writeError(e instanceof Error ? e.message : String(e), "SEARCH_FAILED")
    return 1
  }
}
