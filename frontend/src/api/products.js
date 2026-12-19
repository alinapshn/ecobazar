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