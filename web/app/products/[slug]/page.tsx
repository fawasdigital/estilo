import { notFound } from "next/navigation";
import { cookies } from "next/headers";
import { createClient } from "@/utils/supabase/server";

export const dynamic = "force-dynamic";

export default async function ProductPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const supabase = createClient(await cookies());
  const { data: product } = await supabase
    .from("products").select("*, variants(id,size,color,stock,price)").eq("slug", slug).eq("active", true).maybeSingle();
  if (!product) notFound();
  return (
    <>
      <h1>{product.name}</h1>
      {product.image_url && <img src={product.image_url} alt={product.name} style={{ maxWidth: 360, borderRadius: 8 }} />}
      <p>{product.description}</p>
      <h2>₹{Number(product.price).toFixed(2)}</h2>
      <h3>Sizes and colors</h3>
      <ul>
        {product.variants.map((v: { id: string; size: string; color: string; stock: number }) => (
          <li key={v.id}>{v.size} / {v.color} — {v.stock > 0 ? `${v.stock} in stock` : "out of stock"}</li>
        ))}
      </ul>
      <p><em>Cart and checkout come next.</em></p>
    </>
  );
}
