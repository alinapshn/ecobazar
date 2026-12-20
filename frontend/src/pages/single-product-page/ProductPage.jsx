import { useParams } from "react-router-dom";
import { useProducts } from "../../context/ProductsContext.js";
import { NotFoundPage } from "../not-found/NotFoundPage.jsx";
import { ProductInfo } from "./ProductInfo";
import { ProductTabs } from "./ProductTabs";
import { RelatedProducts } from "./RelatedProducts";

export function ProductPage() {
  const { productId } = useParams();
  const { isLoading, error, products } = useProducts();

  if (isLoading) return <p>Loading...</p>;
  if (error) return <p>{error}</p>;

  const product = products.find((p) => p.id === Number(productId));

  if (!product) return <NotFoundPage />;

  return (
    <>
      <ProductInfo product={product} />
      <ProductTabs product={product} />
      <RelatedProducts currentProduct={product}/>
    </>
  );
}
