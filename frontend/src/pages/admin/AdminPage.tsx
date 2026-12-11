import { Box, Paper, Tab, Tabs } from '@mui/material';
import { useSearchParams } from 'react-router-dom';
import { PageTitle } from '../../components/common';
import CategoriesAdmin from './CategoriesAdmin';
import CustomersAdmin from './CustomersAdmin';
import OrdersAdmin from './OrdersAdmin';
import ProductsAdmin from './ProductsAdmin';

const TABS = [
  { key: 'products', label: 'Products', Component: ProductsAdmin },
  { key: 'categories', label: 'Categories', Component: CategoriesAdmin },
  { key: 'orders', label: 'Orders', Component: OrdersAdmin },
  { key: 'customers', label: 'Customers', Component: CustomersAdmin },
];

export default function AdminPage() {
  const [params, setParams] = useSearchParams();
  const current = TABS.find((t) => t.key === params.get('tab')) ?? TABS[0];

  return (
    <>
      <PageTitle>Administration</PageTitle>
      <Paper sx={{ mb: 2 }}>
        <Tabs value={current.key} onChange={(_, key) => setParams({ tab: key })} variant="scrollable">
          {TABS.map((t) => <Tab key={t.key} value={t.key} label={t.label} data-testid={`admin-tab-${t.key}`} />)}
        </Tabs>
      </Paper>
      <Box><current.Component /></Box>
    </>
  );
}
