import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { createClient } from "@/utils/supabase/server";

async function createProduct(formData: FormData) {
  "use server";
  const supabase = createClient(await cookies());
  const { data, error } = await supabase.from("products").insert({
    name: String(formData.get("name")),
    slug: String(formData.get("slug")),
    description: String(formData.get("description") || ""),
    price: Number(formData.get("price")),
    image_url: String(formData.get("image_url") || "") || null,
  }).select("id").single();
  if (error) throw new Error(error.message);
  redirect(`/admin/products/${data.id}`);
}

export default function NewProduct() {
  return (
    <form action={createProduct} style={{ display: "grid", gap: 12, maxWidth: 420 }}>
      <h1>New product</h1>
      <input name="name" placeholder="Name" required />
      <input name="slug" placeholder="slug-like-this" required pattern="[a-z0-9-]+" />
      <textarea name="description" placeholder="Description" />
      <input name="price" type="number" step="0.01" min="0" placeholder="Price (₹)" required />
      <input name="image_url" placeholder="Image URL (optional)" />
      <button type="submit">Create</button>
    </form>
  );
}
