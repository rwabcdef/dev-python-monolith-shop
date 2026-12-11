import AddShoppingCartIcon from '@mui/icons-material/AddShoppingCart';
import SearchIcon from '@mui/icons-material/Search';
import {
  Box, Button, Card, CardActionArea, CardActions, CardContent, CardMedia, Chip, FormControl, Grid,
  InputAdornment, InputLabel, List, ListItemButton, ListItemText, MenuItem, Pagination, Paper, Select,
  TextField, Typography,
} from '@mui/material';
import { useEffect, useState } from 'react';
import { Link as RouterLink, useSearchParams } from 'react-router-dom';
import { api } from '../api/client';
import type { Product, ProductSort } from '../api/types';
import { useCart } from '../cart/CartContext';
import { ErrorAlert, Loading, money, useLoader } from '../components/common';
import { useNotify } from '../components/Notifier';

const PAGE_SIZE = 12;

export default function ProductsPage() {
  const [params, setParams] = useSearchParams();
  const categoryId = params.get('category') ? Number(params.get('category')) : undefined;
  const search = params.get('q') ?? '';
  const sort = (params.get('sort') as ProductSort) ?? 'name';
  const page = Number(params.get('page') ?? 1);
  const [searchText, setSearchText] = useState(search);

  const categories = useLoader(() => api.categories());
  const products = useLoader(
    () => api.products({ categoryId, search, sort, page, pageSize: PAGE_SIZE }),
    [categoryId, search, sort, page],
  );

  const update = (changes: Record<string, string | number | undefined>) => {
    const next = new URLSearchParams(params);
    Object.entries(changes).forEach(([k, v]) => (v === undefined || v === '' ? next.delete(k) : next.set(k, String(v))));
    if (!('page' in changes)) next.delete('page');
    setParams(next);
  };

  // Debounced search box.
  useEffect(() => {
    const t = setTimeout(() => { if (searchText !== search) update({ q: searchText }); }, 400);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchText]);

  const pageCount = products.data ? Math.ceil(products.data.total / PAGE_SIZE) : 0;

  return (
    <Grid container spacing={3}>
      {/* Left column: filters */}
      <Grid size={{ xs: 12, md: 3 }}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="subtitle1" sx={{ fontWeight: "bold" }} gutterBottom>Categories</Typography>
          <List dense disablePadding>
            <ListItemButton selected={!categoryId} onClick={() => update({ category: undefined })}
              data-testid="category-all">
              <ListItemText primary="All products" />
            </ListItemButton>
            {categories.data?.map((c) => (
              <ListItemButton key={c.CAT_Id} selected={categoryId === c.CAT_Id}
                onClick={() => update({ category: c.CAT_Id })} data-testid={`category-${c.CAT_Id}`}>
                <ListItemText primary={c.CAT_Name} secondary={c.CAT_Desc} />
              </ListItemButton>
            ))}
          </List>
        </Paper>
      </Grid>

      {/* Right column: search bar + product grid */}
      <Grid size={{ xs: 12, md: 9 }}>
        <Grid container spacing={2} sx={{ mb: 2 }}>
          <Grid size={{ xs: 12, sm: 8 }}>
            <TextField
              fullWidth size="small" placeholder="Search products"
              value={searchText} onChange={(e) => setSearchText(e.target.value)}
              slotProps={{
                input: { startAdornment: <InputAdornment position="start"><SearchIcon /></InputAdornment> },
                htmlInput: { 'data-testid': 'search-input' },
              }}
            />
          </Grid>
          <Grid size={{ xs: 12, sm: 4 }}>
            <FormControl fullWidth size="small">
              <InputLabel id="sort-label">Sort by</InputLabel>
              <Select labelId="sort-label" label="Sort by" value={sort}
                onChange={(e) => update({ sort: e.target.value })} data-testid="sort-select">
                <MenuItem value="name">Name</MenuItem>
                <MenuItem value="price_asc">Price: low to high</MenuItem>
                <MenuItem value="price_desc">Price: high to low</MenuItem>
                <MenuItem value="newest">Newest</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>

        <ErrorAlert error={products.error ?? categories.error} />
        {products.loading ? <Loading /> : (
          <>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }} data-testid="result-count">
              {products.data?.total ?? 0} products
            </Typography>
            <Grid container spacing={2}>
              {products.data?.items.map((p) => (
                <Grid key={p.PRD_Id} size={{ xs: 12, sm: 6, lg: 4 }}>
                  <ProductCard product={p} />
                </Grid>
              ))}
            </Grid>
            {pageCount > 1 && (
              <Box sx={{ display: 'flex', justifyContent: 'center', mt: 3 }}>
                <Pagination count={pageCount} page={page} onChange={(_, p) => update({ page: p })}
                  color="primary" data-testid="pagination" />
              </Box>
            )}
          </>
        )}
      </Grid>
    </Grid>
  );
}

function ProductCard({ product }: { product: Product }) {
  const cart = useCart();
  const notify = useNotify();
  const outOfStock = product.PRD_Stock <= 0;

  return (
    <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }} data-testid="product-card">
      <CardActionArea component={RouterLink} to={`/products/${product.PRD_Id}`} sx={{ flexGrow: 1 }}>
        <CardMedia component="img" height="160" image={product.PRD_ImageUrl ?? undefined} alt={product.PRD_Name} />
        <CardContent>
          <Typography variant="subtitle1" sx={{ fontWeight: "bold" }} data-testid="product-name">{product.PRD_Name}</Typography>
          <Typography variant="body2" color="text.secondary" noWrap>{product.PRD_Desc}</Typography>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mt: 1 }}>
            <Typography variant="h6" color="primary" data-testid="product-price">{money(product.PRD_Price)}</Typography>
            <Chip size="small" label={product.CAT_Name} />
          </Box>
        </CardContent>
      </CardActionArea>
      <CardActions>
        <Button
          fullWidth variant="contained" startIcon={<AddShoppingCartIcon />} disabled={outOfStock}
          onClick={() => { cart.add(product); notify(`${product.PRD_Name} added to cart`, 'success'); }}
          data-testid="add-to-cart"
        >
          {outOfStock ? 'Out of stock' : 'Add to cart'}
        </Button>
      </CardActions>
    </Card>
  );
}
