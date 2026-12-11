import AddShoppingCartIcon from '@mui/icons-material/AddShoppingCart';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { Box, Button, Chip, Divider, Grid, Paper, Stack, TextField, Typography } from '@mui/material';
import { useState } from 'react';
import { Link as RouterLink, useParams } from 'react-router-dom';
import { api } from '../api/client';
import { useCart } from '../cart/CartContext';
import { ErrorAlert, Loading, money, useLoader } from '../components/common';
import { useNotify } from '../components/Notifier';

export default function ProductDetailPage() {
  const id = Number(useParams().id);
  const { data: product, error, loading } = useLoader(() => api.product(id), [id]);
  const [qty, setQty] = useState(1);
  const cart = useCart();
  const notify = useNotify();

  if (loading) return <Loading />;
  if (error || !product) return <ErrorAlert error={error ?? 'Not found'} />;

  return (
    <>
      <Button component={RouterLink} to="/" startIcon={<ArrowBackIcon />} sx={{ mb: 2 }}>Back to products</Button>
      <Paper sx={{ p: 3 }}>
        <Grid container spacing={4}>
          <Grid size={{ xs: 12, md: 6 }}>
            <Box component="img" src={product.PRD_ImageUrl ?? undefined} alt={product.PRD_Name}
              sx={{ width: '100%', borderRadius: 1 }} />
          </Grid>
          <Grid size={{ xs: 12, md: 6 }}>
            <Stack spacing={2}>
              <Chip label={product.CAT_Name} sx={{ alignSelf: 'flex-start' }} />
              <Typography variant="h4" component="h1" data-testid="product-title">{product.PRD_Name}</Typography>
              <Typography variant="body2" color="text.secondary">SKU: {product.PRD_Sku}</Typography>
              <Typography variant="h5" color="primary">{money(product.PRD_Price)}</Typography>
              <Divider />
              <Typography>{product.PRD_Desc}</Typography>
              <Typography color={product.PRD_Stock > 0 ? 'success.main' : 'error'} data-testid="product-stock">
                {product.PRD_Stock > 0 ? `${product.PRD_Stock} in stock` : 'Out of stock'}
              </Typography>
              <Stack direction="row" spacing={2}>
                <TextField
                  type="number" label="Quantity" size="small" sx={{ width: 110 }} value={qty}
                  onChange={(e) => setQty(Math.max(1, Math.min(product.PRD_Stock, Number(e.target.value))))}
                  slotProps={{ htmlInput: { min: 1, max: product.PRD_Stock, 'data-testid': 'detail-qty' } }}
                />
                <Button
                  variant="contained" size="large" startIcon={<AddShoppingCartIcon />}
                  disabled={product.PRD_Stock <= 0}
                  onClick={() => { cart.add(product, qty); notify(`${qty} x ${product.PRD_Name} added to cart`, 'success'); }}
                  data-testid="detail-add-to-cart"
                >
                  Add to cart
                </Button>
              </Stack>
            </Stack>
          </Grid>
        </Grid>
      </Paper>
    </>
  );
}
