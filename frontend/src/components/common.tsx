import LockOutlinedIcon from '@mui/icons-material/LockOutlined';
import { Alert, Box, Button, Chip, CircularProgress, Paper, Typography, type ChipProps } from '@mui/material';
import { useCallback, useEffect, useState, type ReactNode } from 'react';
import type { OrderStatus } from '../api/types';
import { useAuth } from '../auth/AuthContext';

export const money = (n: number) =>
  new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' }).format(n);

export const dateTime = (iso?: string) => (iso ? new Date(iso).toLocaleString('en-GB') : '');

const STATUS_COLOR: Record<OrderStatus, ChipProps['color']> = {
  Pending: 'warning',
  Paid: 'info',
  Shipped: 'primary',
  Delivered: 'success',
  Cancelled: 'default',
};

export function StatusChip({ status }: { status: OrderStatus }) {
  return <Chip size="small" label={status} color={STATUS_COLOR[status]} data-testid="order-status" />;
}

export function Loading() {
  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 6 }}>
      <CircularProgress />
    </Box>
  );
}

/** Loads data once (and on `reload()`), tracking loading/error state. */
export function useLoader<T>(load: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T>();
  const [error, setError] = useState<string>();
  const [loading, setLoading] = useState(true);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const run = useCallback(load, deps);

  const reload = useCallback(() => {
    setLoading(true);
    setError(undefined);
    run()
      .then(setData)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [run]);

  useEffect(reload, [reload]);
  return { data, error, loading, reload, setData };
}

export function ErrorAlert({ error }: { error?: string }) {
  return error ? <Alert severity="error" sx={{ my: 2 }}>{error}</Alert> : null;
}

export function PageTitle({ children, action }: { children: ReactNode; action?: ReactNode }) {
  return (
    <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3, gap: 2 }}>
      <Typography variant="h4" component="h1">{children}</Typography>
      {action}
    </Box>
  );
}

/** Renders children only for logged-in users (and admins, if `admin`). */
export function RequireAuth({ children, admin = false }: { children: ReactNode; admin?: boolean }) {
  const { authenticated, isAdmin, login } = useAuth();
  if (!authenticated) {
    return (
      <Paper sx={{ p: 4, textAlign: 'center', maxWidth: 480, mx: 'auto' }}>
        <LockOutlinedIcon color="action" sx={{ fontSize: 48 }} />
        <Typography variant="h6" gutterBottom>Please sign in to continue</Typography>
        <Button variant="contained" onClick={login} data-testid="require-login">Sign in</Button>
      </Paper>
    );
  }
  if (admin && !isAdmin) {
    return <Alert severity="warning">This page needs the shop-admin role.</Alert>;
  }
  return <>{children}</>;
}
