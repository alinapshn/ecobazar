import { ProductCard } from "../../components/ProductCard";
import { useProducts } from "../../context/ProductsContext.js";
import "./relatedProducts.scss";

export function RelatedProducts({ currentProduct }) {
  const { products } = useProducts();

  const related = products
      .filter(
          (product) =>
              product.category === currentProduct.category &&
              product.id !== currentProduct.id &&
              product.inStock,
      )
      .slice(0, 4);

  return (
    <section className="related">
      <div className="container">
        <div className="related__wrapper">
          <h5>Related Products</h5>
          <div className="related__list">
            {related.map((product) => (
              <ProductCard
                key={product.id}
                product={product}
                variant={"default"}
              />
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
