"use client";
import { useEffect, useState } from "react";

// FLAW 3: admin gate is client-side only — the API does not re-check.
export default function AdminPage() {
  const [isAdmin, setIsAdmin] = useState(false);
  useEffect(() => {
    setIsAdmin(localStorage.getItem("role") === "admin");
  }, []);
  if (!isAdmin) return <p>Access denied.</p>;
  return (
    <main>
      <h1>Admin dashboard</h1>
      <p>All users, orders and payouts (loaded straight from Supabase with the service-role key).</p>
    </main>
  );
}
