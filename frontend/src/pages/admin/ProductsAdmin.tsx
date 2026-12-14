import AddIcon from '@mui/icons-material/Add';
import DeleteIcon from '@mui/icons-material/Delete';
import EditIcon from '@mui/icons-material/Edit';
import {
  Button, Chip, Dialog, DialogActions, DialogContent, DialogTitle, FormControlLabel, Grid, IconButton, MenuItem,
  Paper, Switch, Table, TableBody, TableCell, TableContainer, TableHead, TablePagination, TableRow, TextField,
  Toolbar, Typography,
} from '@mui/material';
import { useState } from 'react';
import { api } from '../../api/client';
import type { Category, Product, ProductIn } from '../../api/types';
import { ErrorAlert, Loading, money, useLoader } from '../../components/common';
import { useNotify } from '../../components/Notifier';

const EMPTY: ProductIn = {
  CategoryId: 0, Sku: '', Name: '', Description: '', Price: 0, Stock: 0,
  ImageUrl: '', IsActive: true,
};

export default function ProductsAdmin() {
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const products = useLoader(
    () => api.products({ page: page + 1, pageSize: rowsPerPage, includeInactive: true }),
    [page, rowsPerPage],
  );
  const categories = useLoader(() => api.categories());
  const [editing, setEditing] = useState<{ id?: number; data: ProductIn } | null>(null);
  const notify = useNotify();

  const remove = async (p: Product) => {
    if (!confirm(`Delete ${p.Name}?`)) return;
    try {
      await api.deleteProduct(p.Id);
      notify('Product deleted', 'success');
      products.reload();
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  return (
    <Paper>
      <Toolbar sx={{ justifyContent: 'space-between' }}>
        <Typography variant="h6">Products</Typography>
        <Button variant="contained" startIcon={<AddIcon />} data-testid="product-add"
          onClick={() => setEditing({ data: { ...EMPTY, CategoryId: categories.data?.[0]?.Id ?? 0 } })}>
          New product
        </Button>
      </Toolbar>
      <ErrorAlert error={products.error} />
      {products.loading ? <Loading /> : (
        <TableContainer>
          <Table size="small" data-testid="admin-products-table">
            <TableHead>
              <TableRow>
                <TableCell>Id</TableCell><TableCell>SKU</TableCell><TableCell>Name</TableCell>
                <TableCell>Category</TableCell><TableCell align="right">Price</TableCell>
                <TableCell align="right">Stock</TableCell><TableCell>Status</TableCell><TableCell />
              </TableRow>
            </TableHead>
            <TableBody>
              {products.data?.items.map((p) => (
                <TableRow key={p.Id} hover>
                  <TableCell>{p.Id}</TableCell>
                  <TableCell>{p.Sku}</TableCell>
                  <TableCell>{p.Name}</TableCell>
                  <TableCell>{p.CategoryName}</TableCell>
                  <TableCell align="right">{money(p.Price)}</TableCell>
                  <TableCell align="right">{p.Stock}</TableCell>
                  <TableCell>
                    <Chip size="small" label={p.IsActive ? 'Active' : 'Inactive'}
                      color={p.IsActive ? 'success' : 'default'} />
                  </TableCell>
                  <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                    <IconButton size="small" aria-label="edit"
                      onClick={() => setEditing({ id: p.Id, data: toInput(p) })}><EditIcon /></IconButton>
                    <IconButton size="small" aria-label="delete" onClick={() => remove(p)}><DeleteIcon /></IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
          <TablePagination
            component="div" count={products.data?.total ?? 0} page={page} rowsPerPage={rowsPerPage}
            onPageChange={(_, p) => setPage(p)}
            onRowsPerPageChange={(e) => { setRowsPerPage(Number(e.target.value)); setPage(0); }}
          />
        </TableContainer>
      )}
      {editing && (
        <ProductDialog
          initial={editing} categories={categories.data ?? []}
          onClose={() => setEditing(null)}
          onSaved={() => { setEditing(null); products.reload(); notify('Product saved', 'success'); }}
        />
      )}
    </Paper>
  );
}

function toInput(p: Product): ProductIn {
  const { Id: _id, CreatedAt: _c, UpdatedAt: _u, CategoryName: _n, ...rest } = p;
  return { ...rest, Description: rest.Description ?? '', ImageUrl: rest.ImageUrl ?? '' };
}

function ProductDialog({ initial, categories, onClose, onSaved }: {
  initial: { id?: number; data: ProductIn };
  categories: Category[];
  onClose: () => void;
  onSaved: () => void;
}) {
  const [data, setData] = useState<ProductIn>(initial.data);
  const [error, setError] = useState<string>();
  const set = (patch: Partial<ProductIn>) => setData({ ...data, ...patch });

  const save = async () => {
    try {
      const body = { ...data, Description: data.Description || null, ImageUrl: data.ImageUrl || null };
      if (initial.id) await api.updateProduct(initial.id, body);
      else await api.createProduct(body);
      onSaved();
    } catch (e) {
      setError((e as Error).message);
    }
  };

  return (
    <Dialog open onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>{initial.id ? `Edit product ${initial.id}` : 'New product'}</DialogTitle>
      <DialogContent>
        <Grid container spacing={2} sx={{ mt: 0.5 }}>
          <Grid size={{ xs: 12, sm: 6 }}>
            <TextField fullWidth label="SKU" value={data.Sku} onChange={(e) => set({ Sku: e.target.value })} />
          </Grid>
          <Grid size={{ xs: 12, sm: 6 }}>
            <TextField fullWidth select label="Category" value={data.CategoryId}
              onChange={(e) => set({ CategoryId: Number(e.target.value) })}>
              {categories.map((c) => <MenuItem key={c.Id} value={c.Id}>{c.Name}</MenuItem>)}
            </TextField>
          </Grid>
          <Grid size={12}>
            <TextField fullWidth label="Name" value={data.Name} onChange={(e) => set({ Name: e.target.value })} />
          </Grid>
          <Grid size={12}>
            <TextField fullWidth multiline minRows={2} label="Description" value={data.Description ?? ''}
              onChange={(e) => set({ Description: e.target.value })} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth type="number" label="Price" value={data.Price}
              onChange={(e) => set({ Price: Number(e.target.value) })}
              slotProps={{ htmlInput: { step: '0.01', min: 0 } }} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth type="number" label="Stock" value={data.Stock}
              onChange={(e) => set({ Stock: Number(e.target.value) })}
              slotProps={{ htmlInput: { min: 0 } }} />
          </Grid>
          <Grid size={12}>
            <TextField fullWidth label="Image URL" value={data.ImageUrl ?? ''}
              onChange={(e) => set({ ImageUrl: e.target.value })} />
          </Grid>
          <Grid size={12}>
            <FormControlLabel label="Active"
              control={<Switch checked={data.IsActive} onChange={(e) => set({ IsActive: e.target.checked })} />} />
          </Grid>
        </Grid>
        <ErrorAlert error={error} />
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button variant="contained" onClick={save} data-testid="product-save">Save</Button>
      </DialogActions>
    </Dialog>
  );
}
