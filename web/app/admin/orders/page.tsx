import { cookies } from "next/headers";
import { createClient } from "@/utils/supabase/server";

export default async function Orders() {
  const supabase = createClient(await cookies());
  const { data: orders } = await supabase
    .from("orders").select("id, order_number, status, total, shipping_name, created_at").order("created_at", { ascending: false });
  return (
    <>
      <h1>Orders</h1>
      {orders?.length === 0 && <p>No orders yet.</p>}
      <table cellPadding={8}>
        <tbody>
          {orders?.map((o) => (
            <tr key={o.id}>
              <td>#{o.order_number}</td><td>{o.shipping_name}</td><td>{o.status}</td>
              <td>₹{Number(o.total).toFixed(2)}</td><td>{new Date(o.created_at).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
