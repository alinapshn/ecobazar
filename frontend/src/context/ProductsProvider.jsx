import { useState, useEffect } from "react";
import { ProductsContext } from "./ProductsContext";
import { fetchProducts, fetchCategories, mapProduct } from "../api/products";

export function ProductsProvider({ children }) {
    const [products, setProducts] = useState([]);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        async function loadProducts() {
            try {
                const [apiProducts, categories] = await Promise.all([
                    fetchProducts(),
                    fetchCategories(),
                ]);
                setProducts(apiProducts.map((p) => mapProduct(p, categories)));
            } catch (err) {
                setError(err.message);
            } finally {
                setIsLoading(false);
            }
        }

        loadProducts();
    }, []);

    return (
        <ProductsContext.Provider value={{ products, error, isLoading }}>
            {children}
        </ProductsContext.Provider>
    );
}