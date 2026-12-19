import Link from "next/link";
import { cookies } from "next/headers";
import { createClient } from "@/utils/supabase/server";

export default async function AdminProducts() {
  const supabase = createClient(await cookies());
  const { data: products } = await supabase
    .from("products").select("id, name, slug, price, active, variants(stock)").order("created_at");
  return (
    <>
      <h1>Products</h1>
      <p><Link href="/admin/products/new">+ New product</Link></p>
      <table cellPadding={8} style={{ borderCollapse: "collapse", width: "100%" }}>
        <thead><tr style={{ textAlign: "left" }}><th>Name</th><th>Price</th><th>Variants</th><th>Stock</th><th>Active</th></tr></thead>
        <tbody>
          {products?.map((p) => (
            <tr key={p.id} style={{ borderTop: "1px solid #ddd" }}>
              <td><Link href={`/admin/products/${p.id}`}>{p.name}</Link></td>
              <td>₹{Number(p.price).toFixed(2)}</td>
              <td>{p.variants.length}</td>
              <td>{p.variants.reduce((n: number, v: { stock: number }) => n + v.stock, 0)}</td>
              <td>{p.active ? "Yes" : "No"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
