import type { ReactNode } from "react";
import Link from "next/link";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { createClient } from "@/utils/supabase/server";

export const dynamic = "force-dynamic";

async function signOut() {
  "use server";
  await createClient(await cookies()).auth.signOut();
  redirect("/login");
}

export default async function AdminLayout({ children }: { children: ReactNode }) {
  const supabase = createClient(await cookies());
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");
  const { data: isAdmin } = await supabase.rpc("is_admin");
  if (!isAdmin) {
    return (
      <>
        <h1>No admin access</h1>
        <p>{user.email} is signed in but is not in the admins table.</p>
        <form action={signOut}><button>Sign out</button></form>
      </>
    );
  }
  return (
    <>
      <nav style={{ display: "flex", gap: 16, marginBottom: 16 }}>
        <Link href="/admin">Products</Link>
        <Link href="/admin/orders">Orders</Link>
        <form action={signOut} style={{ marginLeft: "auto" }}><button>Sign out</button></form>
      </nav>
      {children}
    </>
  );
}
