import { useState, useEffect } from "react";
import { useAuth } from "./AuthContext.js";
import {
  fetchCart,
  mapCartItem,
  addCartItem,
  deleteCartItem,
  updateCartItem,
} from "../api/cart.js";
import { ErrorMessage } from "../components/ErrorMessage.jsx";
import { CartContext } from "./CartContext";
import "./cartNotice.scss";

export function CartProvider({ children }) {
  const [guestCart, setGuestCart] = useState(() => {
    const saved = localStorage.getItem("cartItem");
    return saved ? JSON.parse(saved) : [];
  });

  const [error, setError] = useState(null);

  const [serverCart, setServerCart] = useState([]);

  const { token } = useAuth();

  useEffect(() => {
    if (!token) return;

    async function loadCart() {
      for (const item of guestCart) {
        try {
          await addCartItem(token, item.id, item.quantity);
        } catch (err) {
          setError(err.message);
        }
      }

      if (guestCart.length > 0) {
        setGuestCart([]);
      }

      try {
        const data = await fetchCart(token);
        setServerCart(data.items.map((i) => mapCartItem(i)));
      } catch (err) {
        console.error(err.message);
      }
    }

    loadCart();
  }, [token, guestCart]);

  useEffect(() => {
    localStorage.setItem("cartItem", JSON.stringify(guestCart));
  }, [guestCart]);

  useEffect(() => {
    if (!error) return;

    const timer = setTimeout(() => {
      setError(null);
    }, 3000);

    return () => clearTimeout(timer);
  }, [error]);

  const refreshCart = async () => {
    const data = await fetchCart(token);
    setServerCart(data.items.map((i) => mapCartItem(i)));
  };

  const updateQuantity = async (product, newQuantity) => {
    const quantity = parseInt(newQuantity);

    if (isNaN(quantity) || quantity < 1) return;

    if (!token) {
      if (quantity > product.stock) {
        setError("not enough stock");
        return;
      }

      setGuestCart((prevCart) =>
        prevCart.map((item) =>
          item.id === product.id ? { ...item, quantity } : item,
        ),
      );
      return;
    }

    try {
      await updateCartItem(token, product.id, quantity);
      await refreshCart();
    } catch (err) {
      setError(err.message);
    }
  };

  const addToCart = async (product, amount = 1) => {
    if (!token) {
      const inCart = guestCart.find((item) => item.id === product.id);
      const currentQuantity = inCart ? inCart.quantity : 0;

      if (currentQuantity + amount > product.stock) {
        setError("not enough stock");
        return false;
      }

      setGuestCart((prevCart) => {
        const isExist = prevCart.find((item) => item.id === product.id);

        if (isExist) {
          return prevCart.map((item) =>
            item.id === product.id
              ? { ...item, quantity: item.quantity + amount }
              : item,
          );
        }

        return [...prevCart, { ...product, quantity: amount }];
      });
      return true;
    }

    try {
      await addCartItem(token, product.id, amount);
      await refreshCart();
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    }
  };

  const increaseQuantity = async (product) => {
    await updateQuantity(product, product.quantity + 1);
  };

  const decreaseQuantity = async (product) => {
    if (product.quantity > 1) {
      await updateQuantity(product, product.quantity - 1);
    }
  };

  const removeFromCart = async (product) => {
    if (!token) {
      setGuestCart((prevCart) =>
        prevCart.filter((item) => item.id !== product.id),
      );
      return;
    }

    try {
      await deleteCartItem(token, product.id);
      await refreshCart();
    } catch (err) {
      setError(err.message);
    }
  };

  const cart = token ? serverCart : guestCart;

  return (
    <CartContext.Provider
      value={{
        cart,
        addToCart,
        increaseQuantity,
        decreaseQuantity,
        removeFromCart,
        updateQuantity,
      }}
    >
      {children}
      {error && (
        <div className="cart-notice" key={error}>
          <ErrorMessage text={error} />
        </div>
      )}
    </CartContext.Provider>
  );
}
