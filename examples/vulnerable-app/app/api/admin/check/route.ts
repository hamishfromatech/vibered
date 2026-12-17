import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";

// FIX VR-003: server-side admin check — the client guard is cosmetic only.
export async function GET(req: NextRequest) {
  const token = req.headers.get("authorization")?.replace(/^Bearer /, "");
  if (!token) return NextResponse.json({ admin: false }, { status: 401 });
  const anon = createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    { global: { headers: { Authorization: `Bearer ${token}` } } }
  );
  const { data: { user } } = await anon.auth.getUser();
  if (!user) return NextResponse.json({ admin: false }, { status: 401 });
  const { data } = await anon.from("profiles").select("role").eq("id", user.id).single();
  return NextResponse.json({ admin: data?.role === "admin" });
}
