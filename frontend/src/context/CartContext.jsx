import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { api } from '../api';
import { useAuth } from './AuthContext';

const EMPTY = { items: [], item_count: 0, subtotal: 0, delivery_fee: 0, tax: 0, total: 0 };
const CartContext = createContext(null);

export function CartProvider({ children }) {
  const { user } = useAuth();
  const [cart, setCart] = useState(EMPTY);
  const [toast, setToast] = useState(null);

  const notify = useCallback((msg, type = 'ok') => {
    setToast({ msg, type, id: Date.now() });
    setTimeout(() => setToast(null), 2500);
  }, []);

  const refresh = useCallback(async () => {
    if (!user || user.role === 'admin') return setCart(EMPTY);
    try {
      setCart(await api('/api/cart'));
    } catch {
      setCart(EMPTY);
    }
  }, [user]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const addItem = async (menuItemId, quantity = 1, replace = false) => {
    try {
      const next = await api(`/api/cart/items${replace ? '?replace=true' : ''}`, {
        method: 'POST',
        body: { menu_item_id: menuItemId, quantity },
      });
      setCart(next);
      notify('Added to cart');
      return true;
    } catch (e) {
      if (e.status === 409) {
        if (window.confirm(`${e.message}\n\nStart a new cart with this item?`)) {
          return addItem(menuItemId, quantity, true);
        }
        return false;
      }
      notify(e.message, 'error');
      return false;
    }
  };

  const updateQty = async (menuItemId, quantity) => {
    try {
      setCart(await api(`/api/cart/items/${menuItemId}`, { method: 'PATCH', body: { quantity } }));
    } catch (e) {
      notify(e.message, 'error');
    }
  };

  const clear = async () => {
    setCart(await api('/api/cart', { method: 'DELETE' }));
  };

  const qtyOf = (menuItemId) => cart.items.find((i) => i.menu_item_id === menuItemId)?.quantity || 0;

  return (
    <CartContext.Provider value={{ cart, addItem, updateQty, clear, refresh, qtyOf, notify }}>
      {children}
      {toast && <div className={`toast ${toast.type}`} key={toast.id}>{toast.msg}</div>}
    </CartContext.Provider>
  );
}

export const useCart = () => useContext(CartContext);
