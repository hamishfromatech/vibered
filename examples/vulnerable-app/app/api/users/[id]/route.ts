import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";

// FIX VR-002: authenticate the caller and only return their own profile (IDOR fix).
export async function GET(req: NextRequest, { params }: { params: { id: string } }) {
  const token = req.headers.get("authorization")?.replace(/^Bearer /, "");
  if (!token) return NextResponse.json({ error: "unauthorized" }, { status: 401 });

  const anon = createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    { global: { headers: { Authorization: `Bearer ${token}` } } }
  );
  const { data: { user }, error: authErr } = await anon.auth.getUser();
  if (authErr || !user) return NextResponse.json({ error: "unauthorized" }, { status: 401 });
  if (user.id !== params.id) return NextResponse.json({ error: "not found" }, { status: 404 });

  const { data, error } = await anon
    .from("profiles")
    .select("id, email, full_name")   // role no longer leaked cross-account
    .eq("id", params.id)
    .single();
  if (error) return NextResponse.json({ error: "not found" }, { status: 404 });
  return NextResponse.json(data);
}
