import { Button, Grid, Paper, TextField } from '@mui/material';
import { useEffect, useState } from 'react';
import { api } from '../api/client';
import type { CustomerUpdate } from '../api/types';
import { ErrorAlert, Loading, PageTitle, useLoader } from '../components/common';
import { useNotify } from '../components/Notifier';

export default function ProfilePage() {
  const { data, error, loading } = useLoader(() => api.me());
  const [form, setForm] = useState<CustomerUpdate>({
    CUS_FirstName: '', CUS_LastName: '', CUS_Phone: '', CUS_Address: '',
  });
  const notify = useNotify();

  useEffect(() => {
    if (data) {
      setForm({
        CUS_FirstName: data.CUS_FirstName, CUS_LastName: data.CUS_LastName,
        CUS_Phone: data.CUS_Phone ?? '', CUS_Address: data.CUS_Address ?? '',
      });
    }
  }, [data]);

  const field = (key: keyof CustomerUpdate, label: string, extra = {}) => (
    <TextField fullWidth label={label} value={form[key] ?? ''}
      onChange={(e) => setForm({ ...form, [key]: e.target.value })} {...extra} />
  );

  const save = async () => {
    try {
      await api.updateMe({ ...form, CUS_Phone: form.CUS_Phone || null, CUS_Address: form.CUS_Address || null });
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
          <Grid size={12}><TextField fullWidth label="E-mail" value={data?.CUS_Email ?? ''} disabled /></Grid>
          <Grid size={{ xs: 12, sm: 6 }}>{field('CUS_FirstName', 'First name')}</Grid>
          <Grid size={{ xs: 12, sm: 6 }}>{field('CUS_LastName', 'Last name')}</Grid>
          <Grid size={{ xs: 12, sm: 6 }}>{field('CUS_Phone', 'Phone')}</Grid>
          <Grid size={12}>{field('CUS_Address', 'Address', { multiline: true, minRows: 2 })}</Grid>
          <Grid size={12}><Button variant="contained" onClick={save}>Save</Button></Grid>
        </Grid>
      </Paper>
    </>
  );
}
