import { Button, Grid, Paper, TextField } from '@mui/material';
import { useEffect, useState } from 'react';
import { api } from '../api/client';
import type { CustomerUpdate } from '../api/types';
import { ErrorAlert, Loading, PageTitle, useLoader } from '../components/common';
import { useNotify } from '../components/Notifier';

export default function ProfilePage() {
  const { data, error, loading } = useLoader(() => api.me());
  const [form, setForm] = useState<CustomerUpdate>({
    FirstName: '', LastName: '', Phone: '', Address: '',
  });
  const notify = useNotify();

  useEffect(() => {
    if (data) {
      setForm({
        FirstName: data.FirstName, LastName: data.LastName,
        Phone: data.Phone ?? '', Address: data.Address ?? '',
      });
    }
  }, [data]);

  const field = (key: keyof CustomerUpdate, label: string, extra = {}) => (
    <TextField fullWidth label={label} value={form[key] ?? ''}
      onChange={(e) => setForm({ ...form, [key]: e.target.value })} {...extra} />
  );

  const save = async () => {
    try {
      await api.updateMe({ ...form, Phone: form.Phone || null, Address: form.Address || null });
      notify('Profile saved', 'success');
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  if (loading) return <Loading />;
  return (
    <>
      <PageTitle>My profile</PageTitle>
      <ErrorAlert error={error} />
      <Paper sx={{ p: 3, maxWidth: 720 }}>
        <Grid container spacing={2}>
          <Grid size={12}><TextField fullWidth label="E-mail" value={data?.Email ?? ''} disabled /></Grid>
          <Grid size={{ xs: 12, sm: 6 }}>{field('FirstName', 'First name')}</Grid>
          <Grid size={{ xs: 12, sm: 6 }}>{field('LastName', 'Last name')}</Grid>
          <Grid size={{ xs: 12, sm: 6 }}>{field('Phone', 'Phone')}</Grid>
          <Grid size={12}>{field('Address', 'Address', { multiline: true, minRows: 2 })}</Grid>
          <Grid size={12}><Button variant="contained" onClick={save}>Save</Button></Grid>
        </Grid>
      </Paper>
    </>
  );
}
