import type { ReactNode } from "react";
import Link from "next/link";

export const metadata = { title: "Estilo", description: "Estilo polo shirts" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, fontFamily: "system-ui, sans-serif", color: "#111" }}>
        <header style={{ display: "flex", gap: 24, padding: "16px 24px", background: "#1d4ed8", color: "#fff" }}>
          <Link href="/" style={{ color: "#fff", fontWeight: 700 }}>Estilo</Link>
          <Link href="/admin" style={{ color: "#fff", marginLeft: "auto" }}>Admin</Link>
        </header>
        <main style={{ maxWidth: 960, margin: "0 auto", padding: 24 }}>{children}</main>
      </body>
    </html>
  );
}
