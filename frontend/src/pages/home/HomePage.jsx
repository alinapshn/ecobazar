import { Props } from "./Props";
import { IntroProducts } from "./IntroProducts";
import { Banners } from "./Banners";
import { Deals } from "./Deals";
import { Featured } from "./Featured";
import { Feedbacks } from "./Feedbacks";
import { Video } from "./Video";
import { News } from "./News";
import { useProducts } from "../../context/ProductsContext.js";

export function HomePage() {
    const { products } = useProducts();
    return (
        <>
          <Props />
          <IntroProducts />
          <Banners />
          <Deals />
          <Featured products={products} />
          <Feedbacks />
          <Video />
          <News />
        </>
  );
}
