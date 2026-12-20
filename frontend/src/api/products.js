const API_URL = import.meta.env.VITE_API_URL;

export async function fetchProducts() {
    const response = await fetch(`${API_URL}/products`);

    if (!response.ok) {
        throw new Error("failed to load products");
    }

    return response.json();
}

export async function fetchCategories() {
    const response = await fetch(`${API_URL}/categories`);

    if (!response.ok){
        throw new Error("failed to load categories");
    }

    return response.json();
}

export function mapProduct(apiProduct, categories) {
    const category = categories.find((c) => c.id === apiProduct.category_id);

    return {
        id: apiProduct.id,
        name: apiProduct.name,
        image: apiProduct.image,
        description: apiProduct.description,
        category: category.name,
        priceCents: apiProduct.price_cents,
        discountPriceCents: apiProduct.discount_price_cents,
        inStock: apiProduct.stock > 0,
        tags: [],
    };
}