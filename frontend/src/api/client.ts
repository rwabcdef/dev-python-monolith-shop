import { getToken } from '../auth/keycloak';
import type {
  Category, CategoryIn, Customer, CustomerUpdate, Order, OrderCreate, OrderStatus,
  PagedResult, Product, ProductIn, ProductSort,
} from './types';

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' };
  const token = await getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers['Content-Type'] = 'application/json';

  const res = await fetch(`/api${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!res.ok) {
    let message = `${res.status} ${res.statusText}`;
    try {
      const data = await res.json();
      if (typeof data.detail === 'string') message = data.detail;
      else if (Array.isArray(data.detail)) {
        message = data.detail.map((d: { loc?: string[]; msg: string }) =>
          `${d.loc?.slice(1).join('.') ?? ''}: ${d.msg}`).join('; ');
      }
    } catch {
      /* not JSON */
    }
    throw new ApiError(res.status, message);
  }
  return res.status === 204 ? (undefined as T) : ((await res.json()) as T);
}

export interface ProductQuery {
  categoryId?: number;
  search?: string;
  page?: number;
  pageSize?: number;
  sort?: ProductSort;
  includeInactive?: boolean;
}

function qs(params: object): string {
  const q = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') q.set(k, String(v));
  });
  const s = q.toString();
  return s ? `?${s}` : '';
}

export const api = {
  categories: () => request<Category[]>('GET', '/categories'),
  createCategory: (data: CategoryIn) => request<Category>('POST', '/categories', data),
  updateCategory: (id: number, data: CategoryIn) => request<Category>('PUT', `/categories/${id}`, data),
  deleteCategory: (id: number) => request<void>('DELETE', `/categories/${id}`),

  products: (q: ProductQuery = {}) => request<PagedResult<Product>>('GET', `/products${qs(q)}`),
  product: (id: number) => request<Product>('GET', `/products/${id}`),
  createProduct: (data: ProductIn) => request<Product>('POST', '/products', data),
  updateProduct: (id: number, data: ProductIn) => request<Product>('PUT', `/products/${id}`, data),
  deleteProduct: (id: number) => request<void>('DELETE', `/products/${id}`),

  me: () => request<Customer>('GET', '/me'),
  updateMe: (data: CustomerUpdate) => request<Customer>('PUT', '/me', data),
  customers: () => request<Customer[]>('GET', '/customers'),

  myOrders: () => request<Order[]>('GET', '/orders'),
  order: (id: number) => request<Order>('GET', `/orders/${id}`),
  placeOrder: (data: OrderCreate) => request<Order>('POST', '/orders', data),
  payOrder: (id: number) => request<Order>('POST', `/orders/${id}/pay`),
  cancelOrder: (id: number) => request<Order>('POST', `/orders/${id}/cancel`),
  allOrders: (status?: OrderStatus) => request<Order[]>('GET', `/admin/orders${qs({ status })}`),
  setOrderStatus: (id: number, status: OrderStatus) =>
    request<Order>('PUT', `/admin/orders/${id}/status`, { ORD_Status: status }),
};
