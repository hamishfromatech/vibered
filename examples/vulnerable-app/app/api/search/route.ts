import { NextRequest, NextResponse } from "next/server";
import { supabase } from "@/lib/server";

// FIX VR-005: no string interpolation into SQL — parameter via PostgREST filter value.
function escapeLike(s: string) {
  return s.replace(/\\/g, "\\\\").replace(/%/g, "\\%").replace(/_/g, "\\_");
}
export async function GET(req: NextRequest) {
  const q = (req.nextUrl.searchParams.get("q") ?? "").slice(0, 100);
  const { data, error } = await supabase
    .from("profiles")
    .select("id, full_name")
    .ilike("full_name", `%${escapeLike(q)}%`)
    .limit(20);
  if (error) return NextResponse.json({ error: "search failed" }, { status: 500 });
  return NextResponse.json({ results: data });
}
