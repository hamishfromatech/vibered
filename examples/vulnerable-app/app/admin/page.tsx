"use client";
import { useEffect, useState } from "react";

// FIX VR-003: role decision now enforced server-side by /api/admin/check.
export default function AdminPage() {
  const [state, setState] = useState<"loading" | "denied" | "ok">("loading");
  useEffect(() => {
    const token = localStorage.getItem("access_token") ?? "";
    fetch("/api/admin/check", { headers: { Authorization: `Bearer ${token}` } })
      .then((r) => r.json())
      .then((d) => setState(d.admin ? "ok" : "denied"))
      .catch(() => setState("denied"));
  }, []);
  if (state === "loading") return <p>Checking…</p>;
  if (state === "denied") return <p>Access denied.</p>;
  return (
    <main>
      <h1>Admin dashboard</h1>
      <p>Data is served by server routes that re-check the role on every request.</p>
    </main>
  );
}
