const API_URL = import.meta.env.VITE_API_URL;

export async function fetchCart(token) {
  const response = await fetch(`${API_URL}/cart`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) {
    throw new Error("failed to load cart");
  }
  return response.json();
}

export function mapCartItem(item) {
  return {
    id: item.product.id,
    name: item.product.name,
    image: item.product.image,
    priceCents: item.product.price_cents,
    discountPriceCents: item.product.discount_price_cents,
    quantity: item.quantity,
  };
}
