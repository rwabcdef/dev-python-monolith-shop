import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import type { Product } from '../api/types';

export interface CartLine {
  product: Product;
  quantity: number;
}

interface CartState {
  lines: CartLine[];
  count: number;
  total: number;
  add: (product: Product, quantity?: number) => void;
  setQuantity: (productId: number, quantity: number) => void;
  remove: (productId: number) => void;
  clear: () => void;
}

const STORAGE_KEY = 'shop.cart';
const CartContext = createContext<CartState | null>(null);

function load(): CartLine[] {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '[]');
  } catch {
    return [];
  }
}

export function CartProvider({ children }: { children: ReactNode }) {
  const [lines, setLines] = useState<CartLine[]>(load);

  useEffect(() => localStorage.setItem(STORAGE_KEY, JSON.stringify(lines)), [lines]);

  const value = useMemo<CartState>(() => ({
    lines,
    count: lines.reduce((n, l) => n + l.quantity, 0),
    total: lines.reduce((t, l) => t + l.quantity * l.product.PRD_Price, 0),
    add: (product, quantity = 1) =>
      setLines((prev) => {
        const existing = prev.find((l) => l.product.PRD_Id === product.PRD_Id);
        if (existing) {
          return prev.map((l) =>
            l === existing ? { ...l, quantity: Math.min(l.quantity + quantity, product.PRD_Stock) } : l);
        }
        return [...prev, { product, quantity: Math.min(quantity, product.PRD_Stock) }];
      }),
    setQuantity: (productId, quantity) =>
      setLines((prev) => prev.map((l) => (l.product.PRD_Id === productId ? { ...l, quantity } : l))),
    remove: (productId) => setLines((prev) => prev.filter((l) => l.product.PRD_Id !== productId)),
    clear: () => setLines([]),
  }), [lines]);

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart(): CartState {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error('useCart must be used inside CartProvider');
  return ctx;
}
