import AddIcon from '@mui/icons-material/Add';
import DeleteIcon from '@mui/icons-material/Delete';
import EditIcon from '@mui/icons-material/Edit';
import {
  Button, Dialog, DialogActions, DialogContent, DialogTitle, IconButton, Paper, Stack, Table, TableBody,
  TableCell, TableContainer, TableHead, TableRow, TextField, Toolbar, Typography,
} from '@mui/material';
import { useState } from 'react';
import { api } from '../../api/client';
import type { Category, CategoryIn } from '../../api/types';
import { ErrorAlert, Loading, useLoader } from '../../components/common';
import { useNotify } from '../../components/Notifier';

export default function CategoriesAdmin() {
  const { data, error, loading, reload } = useLoader(() => api.categories());
  const [editing, setEditing] = useState<{ id?: number; data: CategoryIn } | null>(null);
  const [dialogError, setDialogError] = useState<string>();
  const notify = useNotify();

  const open = (c?: Category) => {
    setDialogError(undefined);
    setEditing({ id: c?.CAT_Id, data: { CAT_Name: c?.CAT_Name ?? '', CAT_Desc: c?.CAT_Desc ?? '' } });
  };

  const save = async () => {
    if (!editing) return;
    try {
      const body = { ...editing.data, CAT_Desc: editing.data.CAT_Desc || null };
      if (editing.id) await api.updateCategory(editing.id, body);
      else await api.createCategory(body);
      setEditing(null);
      notify('Category saved', 'success');
      reload();
    } catch (e) {
      setDialogError((e as Error).message);
    }
  };

  const remove = async (c: Category) => {
    if (!confirm(`Delete ${c.CAT_Name}?`)) return;
    try {
      await api.deleteCategory(c.CAT_Id);
      notify('Category deleted', 'success');
      reload();
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  return (
    <Paper>
      <Toolbar sx={{ justifyContent: 'space-between' }}>
        <Typography variant="h6">Categories</Typography>
        <Button variant="contained" startIcon={<AddIcon />} onClick={() => open()}>New category</Button>
      </Toolbar>
      <ErrorAlert error={error} />
      {loading ? <Loading /> : (
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow><TableCell>Id</TableCell><TableCell>Name</TableCell><TableCell>Description</TableCell><TableCell /></TableRow>
            </TableHead>
            <TableBody>
              {data?.map((c) => (
                <TableRow key={c.CAT_Id} hover>
                  <TableCell>{c.CAT_Id}</TableCell>
                  <TableCell>{c.CAT_Name}</TableCell>
                  <TableCell>{c.CAT_Desc}</TableCell>
                  <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                    <IconButton size="small" aria-label="edit" onClick={() => open(c)}><EditIcon /></IconButton>
                    <IconButton size="small" aria-label="delete" onClick={() => remove(c)}><DeleteIcon /></IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
      {editing && (
        <Dialog open onClose={() => setEditing(null)} maxWidth="xs" fullWidth>
          <DialogTitle>{editing.id ? 'Edit category' : 'New category'}</DialogTitle>
          <DialogContent>
            <Stack spacing={2} sx={{ mt: 1 }}>
              <TextField label="Name" value={editing.data.CAT_Name}
                onChange={(e) => setEditing({ ...editing, data: { ...editing.data, CAT_Name: e.target.value } })} />
              <TextField label="Description" multiline minRows={2} value={editing.data.CAT_Desc ?? ''}
                onChange={(e) => setEditing({ ...editing, data: { ...editing.data, CAT_Desc: e.target.value } })} />
              <ErrorAlert error={dialogError} />
            </Stack>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setEditing(null)}>Cancel</Button>
            <Button variant="contained" onClick={save}>Save</Button>
          </DialogActions>
        </Dialog>
      )}
    </Paper>
  );
}
