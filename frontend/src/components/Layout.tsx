import AccountCircle from '@mui/icons-material/AccountCircle';
import AdminPanelSettingsIcon from '@mui/icons-material/AdminPanelSettings';
import ReceiptLongIcon from '@mui/icons-material/ReceiptLong';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import StorefrontIcon from '@mui/icons-material/Storefront';
import {
  AppBar, Badge, Box, Button, Container, IconButton, Menu, MenuItem, Toolbar, Tooltip, Typography,
} from '@mui/material';
import { useState } from 'react';
import { Link as RouterLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';
import { useCart } from '../cart/CartContext';

export default function Layout() {
  const { authenticated, username, isAdmin, login, register, logout } = useAuth();
  const { count } = useCart();
  const navigate = useNavigate();
  const [menuAnchor, setMenuAnchor] = useState<HTMLElement | null>(null);

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <AppBar position="sticky">
        <Toolbar sx={{ gap: 1 }}>
          <StorefrontIcon />
          <Typography
            variant="h6"
            component={RouterLink}
            to="/"
            sx={{ color: 'inherit', textDecoration: 'none', flexGrow: 1 }}
            data-testid="nav-home"
          >
            Monolith Shop
          </Typography>

          {authenticated && (
            <Button color="inherit" component={RouterLink} to="/orders" startIcon={<ReceiptLongIcon />}
              data-testid="nav-orders">
              My orders
            </Button>
          )}
          {isAdmin && (
            <Button color="inherit" component={RouterLink} to="/admin" startIcon={<AdminPanelSettingsIcon />}
              data-testid="nav-admin">
              Admin
            </Button>
          )}

          <Tooltip title="Cart">
            <IconButton color="inherit" component={RouterLink} to="/cart" data-testid="nav-cart">
              <Badge badgeContent={count} color="secondary" showZero
                slotProps={{ badge: { 'data-testid': 'cart-count' } as object }}>
                <ShoppingCartIcon />
              </Badge>
            </IconButton>
          </Tooltip>

          {authenticated ? (
            <>
              <Button color="inherit" startIcon={<AccountCircle />} onClick={(e) => setMenuAnchor(e.currentTarget)}
                data-testid="nav-user">
                {username}
              </Button>
              <Menu anchorEl={menuAnchor} open={!!menuAnchor} onClose={() => setMenuAnchor(null)}>
                <MenuItem onClick={() => { setMenuAnchor(null); navigate('/profile'); }}>Profile</MenuItem>
                <MenuItem onClick={logout} data-testid="nav-logout">Sign out</MenuItem>
              </Menu>
            </>
          ) : (
            <>
              <Button color="inherit" onClick={register}>Register</Button>
              <Button color="inherit" variant="outlined" onClick={login} data-testid="nav-login">Sign in</Button>
            </>
          )}
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" component="main" sx={{ py: 4, flexGrow: 1 }}>
        <Outlet />
      </Container>

      <Box component="footer" sx={{ py: 2, textAlign: 'center', color: 'text.secondary', bgcolor: 'grey.100' }}>
        <Typography variant="body2">Python Monolith Shop - development &amp; testing build</Typography>
      </Box>
    </Box>
  );
}
