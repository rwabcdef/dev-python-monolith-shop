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
  PRD_CAT_Id: 0, PRD_Sku: '', PRD_Name: '', PRD_Desc: '', PRD_Price: 0, PRD_Stock: 0,
  PRD_ImageUrl: '', PRD_IsActive: true,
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
    if (!confirm(`Delete ${p.PRD_Name}?`)) return;
    try {
      await api.deleteProduct(p.PRD_Id);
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
          onClick={() => setEditing({ data: { ...EMPTY, PRD_CAT_Id: categories.data?.[0]?.CAT_Id ?? 0 } })}>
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
                <TableRow key={p.PRD_Id} hover>
                  <TableCell>{p.PRD_Id}</TableCell>
                  <TableCell>{p.PRD_Sku}</TableCell>
                  <TableCell>{p.PRD_Name}</TableCell>
                  <TableCell>{p.CAT_Name}</TableCell>
                  <TableCell align="right">{money(p.PRD_Price)}</TableCell>
                  <TableCell align="right">{p.PRD_Stock}</TableCell>
                  <TableCell>
                    <Chip size="small" label={p.PRD_IsActive ? 'Active' : 'Inactive'}
                      color={p.PRD_IsActive ? 'success' : 'default'} />
                  </TableCell>
                  <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                    <IconButton size="small" aria-label="edit"
                      onClick={() => setEditing({ id: p.PRD_Id, data: toInput(p) })}><EditIcon /></IconButton>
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
  const { PRD_Id: _id, PRD_CreatedAt: _c, PRD_UpdatedAt: _u, CAT_Name: _n, ...rest } = p;
  return { ...rest, PRD_Desc: rest.PRD_Desc ?? '', PRD_ImageUrl: rest.PRD_ImageUrl ?? '' };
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
      const body = { ...data, PRD_Desc: data.PRD_Desc || null, PRD_ImageUrl: data.PRD_ImageUrl || null };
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
            <TextField fullWidth label="SKU" value={data.PRD_Sku} onChange={(e) => set({ PRD_Sku: e.target.value })} />
          </Grid>
          <Grid size={{ xs: 12, sm: 6 }}>
            <TextField fullWidth select label="Category" value={data.PRD_CAT_Id}
              onChange={(e) => set({ PRD_CAT_Id: Number(e.target.value) })}>
              {categories.map((c) => <MenuItem key={c.CAT_Id} value={c.CAT_Id}>{c.CAT_Name}</MenuItem>)}
            </TextField>
          </Grid>
          <Grid size={12}>
            <TextField fullWidth label="Name" value={data.PRD_Name} onChange={(e) => set({ PRD_Name: e.target.value })} />
          </Grid>
          <Grid size={12}>
            <TextField fullWidth multiline minRows={2} label="Description" value={data.PRD_Desc ?? ''}
              onChange={(e) => set({ PRD_Desc: e.target.value })} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth type="number" label="Price" value={data.PRD_Price}
              onChange={(e) => set({ PRD_Price: Number(e.target.value) })}
              slotProps={{ htmlInput: { step: '0.01', min: 0 } }} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth type="number" label="Stock" value={data.PRD_Stock}
              onChange={(e) => set({ PRD_Stock: Number(e.target.value) })}
              slotProps={{ htmlInput: { min: 0 } }} />
          </Grid>
          <Grid size={12}>
            <TextField fullWidth label="Image URL" value={data.PRD_ImageUrl ?? ''}
              onChange={(e) => set({ PRD_ImageUrl: e.target.value })} />
          </Grid>
          <Grid size={12}>
            <FormControlLabel label="Active"
              control={<Switch checked={data.PRD_IsActive} onChange={(e) => set({ PRD_IsActive: e.target.checked })} />} />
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
