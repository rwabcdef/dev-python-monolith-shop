import DeleteIcon from '@mui/icons-material/Delete';
import {
  Alert, Box, Button, Card, CardContent, Divider, Grid, IconButton, Paper, Stack, Table, TableBody, TableCell,
  TableContainer, TableHead, TableRow, TextField, Typography,
} from '@mui/material';
import { useEffect, useState } from 'react';
import { Link as RouterLink, useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { useCart } from '../cart/CartContext';
import { ErrorAlert, PageTitle, money } from '../components/common';
import { useNotify } from '../components/Notifier';

export default function CartPage() {
  const cart = useCart();
  const { authenticated, login } = useAuth();
  const navigate = useNavigate();
  const notify = useNotify();
  const [address, setAddress] = useState('');
  const [error, setError] = useState<string>();
  const [placing, setPlacing] = useState(false);

  // Prefill the shipping address from the customer profile.
  useEffect(() => {
    if (authenticated) api.me().then((c) => setAddress((a) => a || c.CUS_Address || '')).catch(() => {});
  }, [authenticated]);

  const placeOrder = async () => {
    setPlacing(true);
    setError(undefined);
    try {
      const order = await api.placeOrder({
        items: cart.lines.map((l) => ({ ORI_PRD_Id: l.product.PRD_Id, ORI_Quantity: l.quantity })),
        ORD_ShipAddress: address || null,
      });
      cart.clear();
      notify(`Order ${order.ORD_Number} placed`, 'success');
      navigate(`/orders/${order.ORD_Id}`);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setPlacing(false);
    }
  };

  if (cart.lines.length === 0) {
    return (
      <>
        <PageTitle>Your cart</PageTitle>
        <Alert severity="info" data-testid="cart-empty">
          Your cart is empty. <Button component={RouterLink} to="/" size="small">Browse products</Button>
        </Alert>
      </>
    );
  }

  return (
    <>
      <PageTitle>Your cart</PageTitle>
      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 8 }}>
          <TableContainer component={Paper}>
            <Table data-testid="cart-table">
              <TableHead>
                <TableRow>
                  <TableCell>Product</TableCell>
                  <TableCell align="right">Price</TableCell>
                  <TableCell align="center" width={120}>Qty</TableCell>
                  <TableCell align="right">Total</TableCell>
                  <TableCell />
                </TableRow>
              </TableHead>
              <TableBody>
                {cart.lines.map(({ product, quantity }) => (
                  <TableRow key={product.PRD_Id} data-testid="cart-row">
                    <TableCell>{product.PRD_Name}</TableCell>
                    <TableCell align="right">{money(product.PRD_Price)}</TableCell>
                    <TableCell align="center">
                      <TextField
                        type="number" size="small" value={quantity}
                        onChange={(e) => cart.setQuantity(product.PRD_Id, Math.max(1, Number(e.target.value)))}
                        slotProps={{ htmlInput: { min: 1, 'data-testid': 'cart-qty' } }}
                      />
                    </TableCell>
                    <TableCell align="right">{money(product.PRD_Price * quantity)}</TableCell>
                    <TableCell>
                      <IconButton aria-label="remove" onClick={() => cart.remove(product.PRD_Id)}
                        data-testid="cart-remove">
                        <DeleteIcon />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Grid>

        <Grid size={{ xs: 12, md: 4 }}>
          <Card>
            <CardContent>
              <Stack spacing={2}>
                <Typography variant="h6">Order summary</Typography>
                <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                  <Typography>Items</Typography><Typography>{cart.count}</Typography>
                </Box>
                <Divider />
                <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                  <Typography variant="h6">Total</Typography>
                  <Typography variant="h6" data-testid="cart-total">{money(cart.total)}</Typography>
                </Box>
                {authenticated ? (
                  <>
                    <TextField
                      label="Shipping address" multiline minRows={2} value={address}
                      onChange={(e) => setAddress(e.target.value)}
                      slotProps={{ htmlInput: { 'data-testid': 'ship-address' } }}
                    />
                    <ErrorAlert error={error} />
                    <Button variant="contained" size="large" onClick={placeOrder} disabled={placing}
                      data-testid="place-order">
                      {placing ? 'Placing order...' : 'Place order'}
                    </Button>
                  </>
                ) : (
                  <Button variant="contained" size="large" onClick={login} data-testid="checkout-login">
                    Sign in to check out
                  </Button>
                )}
              </Stack>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </>
  );
}
