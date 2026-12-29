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

export async function addCartItem(token, productId, quantity) {
  const response = await fetch(`${API_URL}/cart/items`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ product_id: productId, quantity }),
  });

  if (response.status === 409) {
    throw new Error("not enough stock");
  }

  if (!response.ok) {
    throw new Error("failed to add item to cart");
  }

  return response.json();
}

export async function updateCartItem(token, productId, quantity) {
  const response = await fetch(`${API_URL}/cart/items/${productId}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ quantity }),
  });

  if (response.status === 409) {
    throw new Error("not enough stock");
  }

  if (!response.ok) {
    throw new Error("failed to update cart item");
  }

  return response.json();
}

export async function deleteCartItem(token, productId) {
  const response = await fetch(`${API_URL}/cart/items/${productId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!response.ok) {
    throw new Error("failed to delete cart item");
  }
}
