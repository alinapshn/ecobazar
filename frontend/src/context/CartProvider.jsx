import { useState, useEffect } from "react";
import { useAuth } from "./AuthContext.js";
import {
  fetchCart,
  mapCartItem,
  addCartItem,
  deleteCartItem,
} from "../api/cart.js";
import { CartContext } from "./CartContext";

export function CartProvider({ children }) {
  const [guestCart, setGuestCart] = useState(() => {
    const saved = localStorage.getItem("cartItem");
    return saved ? JSON.parse(saved) : [];
  });

  const [serverCart, setServerCart] = useState([]);

  const { token } = useAuth();

  useEffect(() => {
    if (!token) return;

    async function loadCart() {
      try {
        const data = await fetchCart(token);
        setServerCart(data.items.map((i) => mapCartItem(i)));
      } catch (err) {
        console.error(err.message);
      }
    }

    loadCart();
  }, [token]);

  useEffect(() => {
    localStorage.setItem("cartItem", JSON.stringify(guestCart));
  }, [guestCart]);

  const refreshCart = async () => {
    const data = await fetchCart(token);
    setServerCart(data.items.map((i) => mapCartItem(i)));
  };

  const addToCart = async (product, amount = 1) => {
    if (!token) {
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
      return;
    }

    try {
      await addCartItem(token, product.id, amount);
      await refreshCart();
    } catch (err) {
      console.error(err.message);
    }
  };

  const increaseQuantity = (product) => {
    setGuestCart((prevCart) => {
      return prevCart.map((item) =>
        item.id === product.id
          ? { ...item, quantity: item.quantity + 1 }
          : item,
      );
    });
  };

  const decreaseQuantity = (product) => {
    setGuestCart((prevCart) => {
      return prevCart.map((item) =>
        item.id === product.id && item.quantity > 1
          ? { ...item, quantity: item.quantity - 1 }
          : item,
      );
    });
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
      console.error(err.message);
    }
  };

  const updateQuantity = (product, newQuantity) => {
    const quantity = parseInt(newQuantity);

    if (!isNaN(quantity) && quantity > 0) {
      setGuestCart((prevCart) =>
        prevCart.map((item) =>
          item.id === product.id ? { ...item, quantity } : item,
        ),
      );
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
    </CartContext.Provider>
  );
}
