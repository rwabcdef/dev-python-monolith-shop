// Field names match the API JSON, which uses the backend's model names
// (backend/app/models.py), not the database column names.

export interface PagedResult<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
}

export interface Category {
  Id: number;
  Name: string;
  Description: string | null;
  CreatedAt?: string;
}
export type CategoryIn = Pick<Category, 'Name' | 'Description'>;

export interface Product {
  Id: number;
  CategoryId: number;
  Sku: string;
  Name: string;
  Description: string | null;
  Price: number;
  Stock: number;
  ImageUrl: string | null;
  IsActive: boolean;
  CreatedAt?: string;
  UpdatedAt?: string;
  CategoryName?: string | null;
}
export type ProductIn = Omit<Product, 'Id' | 'CreatedAt' | 'UpdatedAt' | 'CategoryName'>;
export type ProductSort = 'name' | 'price_asc' | 'price_desc' | 'newest';

export interface Customer {
  Id: number;
  KeycloakId: string | null;
  Email: string;
  FirstName: string;
  LastName: string;
  Phone: string | null;
  Address: string | null;
  CreatedAt?: string;
}
export type CustomerUpdate = Pick<Customer, 'FirstName' | 'LastName' | 'Phone' | 'Address'>;

export const ORDER_STATUSES = ['Pending', 'Paid', 'Shipped', 'Delivered', 'Cancelled'] as const;
export type OrderStatus = (typeof ORDER_STATUSES)[number];

export interface OrderItem {
  Id: number;
  OrderId: number;
  ProductId: number;
  Quantity: number;
  UnitPrice: number;
  LineTotal: number;
  ProductName: string | null;
  ProductSku: string | null;
}

export interface Order {
  Id: number;
  CustomerId: number;
  Number: string;
  Status: OrderStatus;
  Total: number;
  ShipAddress: string;
  CreatedAt: string;
  CustomerEmail: string | null;
  items: OrderItem[];
}

export interface OrderCreate {
  items: { ProductId: number; Quantity: number }[];
  ShipAddress?: string | null;
}
