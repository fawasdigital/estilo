import Link from "next/link";
import { cookies } from "next/headers";
import { createClient } from "@/utils/supabase/server";

export const dynamic = "force-dynamic";

export default async function Home() {
  const supabase = createClient(await cookies());
  const { data: products, error } = await supabase
    .from("products").select("id, slug, name, price, image_url").eq("active", true).order("created_at");
  return (
    <>
      <h1>Products</h1>
      {error && <p style={{ color: "crimson" }}>Could not load products: {error.message}</p>}
      {products?.length === 0 && <p>No products yet. Add some in the admin.</p>}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(200px,1fr))", gap: 16 }}>
        {products?.map((p) => (
          <Link key={p.id} href={`/products/${p.slug}`} style={{ border: "1px solid #ddd", borderRadius: 8, padding: 12, color: "inherit", textDecoration: "none" }}>
            {p.image_url && <img src={p.image_url} alt={p.name} style={{ width: "100%", borderRadius: 6 }} />}
            <strong>{p.name}</strong>
            <div>₹{Number(p.price).toFixed(2)}</div>
          </Link>
        ))}
      </div>
    </>
  );
}
