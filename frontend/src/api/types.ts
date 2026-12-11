// Field names match the database columns and the API JSON exactly.

export interface PagedResult<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
}

export interface Category {
  CAT_Id: number;
  CAT_Name: string;
  CAT_Desc: string | null;
  CAT_CreatedAt?: string;
}
export type CategoryIn = Pick<Category, 'CAT_Name' | 'CAT_Desc'>;

export interface Product {
  PRD_Id: number;
  PRD_CAT_Id: number;
  PRD_Sku: string;
  PRD_Name: string;
  PRD_Desc: string | null;
  PRD_Price: number;
  PRD_Stock: number;
  PRD_ImageUrl: string | null;
  PRD_IsActive: boolean;
  PRD_CreatedAt?: string;
  PRD_UpdatedAt?: string;
  CAT_Name?: string | null;
}
export type ProductIn = Omit<Product, 'PRD_Id' | 'PRD_CreatedAt' | 'PRD_UpdatedAt' | 'CAT_Name'>;
export type ProductSort = 'name' | 'price_asc' | 'price_desc' | 'newest';

export interface Customer {
  CUS_Id: number;
  CUS_KeycloakId: string | null;
  CUS_Email: string;
  CUS_FirstName: string;
  CUS_LastName: string;
  CUS_Phone: string | null;
  CUS_Address: string | null;
  CUS_CreatedAt?: string;
}
export type CustomerUpdate = Pick<Customer, 'CUS_FirstName' | 'CUS_LastName' | 'CUS_Phone' | 'CUS_Address'>;

export const ORDER_STATUSES = ['Pending', 'Paid', 'Shipped', 'Delivered', 'Cancelled'] as const;
export type OrderStatus = (typeof ORDER_STATUSES)[number];

export interface OrderItem {
  ORI_Id: number;
  ORI_ORD_Id: number;
  ORI_PRD_Id: number;
  ORI_Quantity: number;
  ORI_UnitPrice: number;
  ORI_LineTotal: number;
  PRD_Name: string | null;
  PRD_Sku: string | null;
}

export interface Order {
  ORD_Id: number;
  ORD_CUS_Id: number;
  ORD_Number: string;
  ORD_Status: OrderStatus;
  ORD_Total: number;
  ORD_ShipAddress: string;
  ORD_CreatedAt: string;
  CUS_Email: string | null;
  items: OrderItem[];
}

export interface OrderCreate {
  items: { ORI_PRD_Id: number; ORI_Quantity: number }[];
  ORD_ShipAddress?: string | null;
}
