import { describe, test, expect } from "bun:test"
import { resolveLocations, buildUrl } from "../src/commands/search.js"

describe("instahyre-search location alias resolution", () => {
  test("resolves Delhi NCR variants to Delhi, Noida, Gurgaon", () => {
    expect(resolveLocations("Delhi NCR")).toEqual(["Delhi", "Noida", "Gurgaon"])
    expect(resolveLocations("delhi/ncr")).toEqual(["Delhi", "Noida", "Gurgaon"])
    expect(resolveLocations("NCR")).toEqual(["Delhi", "Noida", "Gurgaon"])
  })

  test("resolves city and remote aliases case-insensitively", () => {
    expect(resolveLocations("Bengaluru")).toEqual(["Bangalore"])
    expect(resolveLocations("Bombay")).toEqual(["Mumbai"])
    expect(resolveLocations("Gurugram")).toEqual(["Gurgaon"])
    expect(resolveLocations("Remote")).toEqual(["Work From Home"])
    expect(resolveLocations("WFH")).toEqual(["Work From Home"])
    expect(resolveLocations("India")).toEqual(["Anywhere in India"])
  })

  test("deduplicates comma-separated locations and preserves unknown cities", () => {
    expect(resolveLocations("Delhi NCR, Noida, Jaipur")).toEqual([
      "Delhi",
      "Noida",
      "Gurgaon",
      "Jaipur",
    ])
  })

  test("buildUrl appends resolved jobLocations params", () => {
    const url = buildUrl({
      query: "backend",
      location: "Bengaluru, Remote",
      jobage: 0,
      page: 1,
      format: "json",
    })
    const parsed = new URL(url)
    expect(parsed.searchParams.get("skills")).toBe("backend")
    expect(parsed.searchParams.getAll("jobLocations")).toEqual([
      "Bangalore",
      "Work From Home",
    ])
    expect(parsed.searchParams.get("offset")).toBe("0")
  })
})
