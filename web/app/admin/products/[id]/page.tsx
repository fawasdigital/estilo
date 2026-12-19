import { notFound } from "next/navigation";
import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { createClient } from "@/utils/supabase/server";

async function addVariant(formData: FormData) {
  "use server";
  const supabase = createClient(await cookies());
  const productId = String(formData.get("product_id"));
  const { error } = await supabase.from("variants").insert({
    product_id: productId,
    size: String(formData.get("size")),
    color: String(formData.get("color")),
    stock: Number(formData.get("stock")),
  });
  if (error) throw new Error(error.message);
  revalidatePath(`/admin/products/${productId}`);
}

async function updateStock(formData: FormData) {
  "use server";
  const supabase = createClient(await cookies());
  const { error } = await supabase.from("variants")
    .update({ stock: Number(formData.get("stock")) }).eq("id", String(formData.get("variant_id")));
  if (error) throw new Error(error.message);
  revalidatePath(`/admin/products/${String(formData.get("product_id"))}`);
}

async function deleteVariant(formData: FormData) {
  "use server";
  const supabase = createClient(await cookies());
  await supabase.from("variants").delete().eq("id", String(formData.get("variant_id")));
  revalidatePath(`/admin/products/${String(formData.get("product_id"))}`);
}

async function toggleActive(formData: FormData) {
  "use server";
  const supabase = createClient(await cookies());
  const id = String(formData.get("product_id"));
  await supabase.from("products").update({ active: formData.get("active") === "true" }).eq("id", id);
  revalidatePath(`/admin/products/${id}`);
}

export default async function EditProduct({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const supabase = createClient(await cookies());
  const { data: p } = await supabase.from("products").select("*, variants(*)").eq("id", id).maybeSingle();
  if (!p) notFound();
  return (
    <>
      <h1>{p.name} <small style={{ fontWeight: 400 }}>₹{Number(p.price).toFixed(2)}</small></h1>
      <form action={toggleActive}>
        <input type="hidden" name="product_id" value={p.id} />
        <input type="hidden" name="active" value={String(!p.active)} />
        <button>{p.active ? "Hide from store" : "Show in store"}</button>
      </form>
      <h2>Variants (size / color / stock)</h2>
      <table cellPadding={6}>
        <tbody>
          {p.variants.map((v: { id: string; size: string; color: string; stock: number }) => (
            <tr key={v.id}>
              <td>{v.size}</td><td>{v.color}</td>
              <td>
                <form action={updateStock} style={{ display: "flex", gap: 6 }}>
                  <input type="hidden" name="variant_id" value={v.id} />
                  <input type="hidden" name="product_id" value={p.id} />
                  <input name="stock" type="number" min="0" defaultValue={v.stock} style={{ width: 70 }} />
                  <button>Save</button>
                </form>
              </td>
              <td>
                <form action={deleteVariant}>
                  <input type="hidden" name="variant_id" value={v.id} />
                  <input type="hidden" name="product_id" value={p.id} />
                  <button>Delete</button>
                </form>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <h3>Add variant</h3>
      <form action={addVariant} style={{ display: "flex", gap: 8 }}>
        <input type="hidden" name="product_id" value={p.id} />
        <input name="size" placeholder="Size (M)" required />
        <input name="color" placeholder="Color (Navy)" required />
        <input name="stock" type="number" min="0" defaultValue={0} style={{ width: 80 }} />
        <button>Add</button>
      </form>
    </>
  );
}
