import { describe, test, expect } from "bun:test"
import { htmlFetch, type FetchFn } from "../src/helpers.js"

describe("indeed-india htmlFetch Cloudflare fast-fail", () => {
  test("fast-fails on 403 with INDEED_CLOUDFLARE_STATIC_PAGE without retrying", async () => {
    let calls = 0
    const mockFetch: FetchFn = async () => {
      calls++
      return {
        status: 403,
        body: "<html><!-- INDEED_CLOUDFLARE_STATIC_PAGE -->Just a moment...</html>",
      }
    }

    await expect(htmlFetch("https://in.indeed.com/viewjob?jk=abc", mockFetch)).rejects.toThrow(
      "Blocked by Cloudflare anti-bot challenge (HTTP 403)",
    )
    expect(calls).toBe(1)
  })

  test("fast-fails on 401 with INDEED_CLOUDFLARE_STATIC_PAGE without retrying", async () => {
    let calls = 0
    const mockFetch: FetchFn = async () => {
      calls++
      return {
        status: 401,
        body: "<html>INDEED_CLOUDFLARE_STATIC_PAGE</html>",
      }
    }

    await expect(htmlFetch("https://in.indeed.com/viewjob?jk=abc", mockFetch)).rejects.toThrow(
      "Blocked by Cloudflare anti-bot challenge (HTTP 401)",
    )
    expect(calls).toBe(1)
  })

  test("returns empty string on 404 and body on 200", async () => {
    const notFound: FetchFn = async () => ({ status: 404, body: "Not Found" })
    expect(await htmlFetch("https://in.indeed.com/viewjob?jk=missing", notFound)).toBe("")

    const ok: FetchFn = async () => ({ status: 200, body: "<html>ok</html>" })
    expect(await htmlFetch("https://in.indeed.com/viewjob?jk=ok", ok)).toBe("<html>ok</html>")
  })
})
