import { CssBaseline, ThemeProvider, createTheme } from '@mui/material';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './auth/AuthContext';
import { initKeycloak } from './auth/keycloak';
import { CartProvider } from './cart/CartContext';
import Layout from './components/Layout';
import { NotifierProvider } from './components/Notifier';
import { RequireAuth } from './components/common';
import AdminPage from './pages/admin/AdminPage';
import CartPage from './pages/CartPage';
import OrderDetailPage from './pages/OrderDetailPage';
import OrdersPage from './pages/OrdersPage';
import ProductDetailPage from './pages/ProductDetailPage';
import ProductsPage from './pages/ProductsPage';
import ProfilePage from './pages/ProfilePage';

const theme = createTheme({
  palette: {
    primary: { main: '#1e5aa8' },
    secondary: { main: '#f57c00' },
    background: { default: '#f5f7fa' },
  },
  shape: { borderRadius: 8 },
});

await initKeycloak();

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AuthProvider>
        <CartProvider>
          <NotifierProvider>
            <BrowserRouter>
              <Routes>
                <Route element={<Layout />}>
                  <Route index element={<ProductsPage />} />
                  <Route path="products/:id" element={<ProductDetailPage />} />
                  <Route path="cart" element={<CartPage />} />
                  <Route path="orders" element={<RequireAuth><OrdersPage /></RequireAuth>} />
                  <Route path="orders/:id" element={<RequireAuth><OrderDetailPage /></RequireAuth>} />
                  <Route path="profile" element={<RequireAuth><ProfilePage /></RequireAuth>} />
                  <Route path="admin" element={<RequireAuth admin><AdminPage /></RequireAuth>} />
                  <Route path="*" element={<ProductsPage />} />
                </Route>
              </Routes>
            </BrowserRouter>
          </NotifierProvider>
        </CartProvider>
      </AuthProvider>
    </ThemeProvider>
  </StrictMode>,
);
