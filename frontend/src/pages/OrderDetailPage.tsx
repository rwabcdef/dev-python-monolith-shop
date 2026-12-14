import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import {
  Button, Card, CardContent, Grid, Paper, Stack, Table, TableBody, TableCell, TableContainer, TableHead,
  TableRow, Typography,
} from '@mui/material';
import { Link as RouterLink, useParams } from 'react-router-dom';
import { api } from '../api/client';
import type { Order } from '../api/types';
import { ErrorAlert, Loading, StatusChip, dateTime, money, useLoader } from '../components/common';
import { useNotify } from '../components/Notifier';

export default function OrderDetailPage() {
  const id = Number(useParams().id);
  const { data: order, error, loading, setData } = useLoader(() => api.order(id), [id]);
  const notify = useNotify();

  const act = async (action: (id: number) => Promise<Order>, message: string) => {
    try {
      setData(await action(id));
      notify(message, 'success');
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  if (loading) return <Loading />;
  if (error || !order) return <ErrorAlert error={error ?? 'Not found'} />;

  return (
    <>
      <Button component={RouterLink} to="/orders" startIcon={<ArrowBackIcon />} sx={{ mb: 2 }}>My orders</Button>
      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 8 }}>
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>SKU</TableCell>
                  <TableCell>Product</TableCell>
                  <TableCell align="right">Unit price</TableCell>
                  <TableCell align="right">Qty</TableCell>
                  <TableCell align="right">Line total</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {order.items.map((i) => (
                  <TableRow key={i.Id} data-testid="order-item-row">
                    <TableCell>{i.ProductSku}</TableCell>
                    <TableCell>{i.ProductName}</TableCell>
                    <TableCell align="right">{money(i.UnitPrice)}</TableCell>
                    <TableCell align="right">{i.Quantity}</TableCell>
                    <TableCell align="right">{money(i.LineTotal)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Grid>
        <Grid size={{ xs: 12, md: 4 }}>
          <Card>
            <CardContent>
              <Stack spacing={1.5}>
                <Typography variant="h6" data-testid="order-number">{order.Number}</Typography>
                <StatusChip status={order.Status} />
                <Typography variant="body2" color="text.secondary">{dateTime(order.CreatedAt)}</Typography>
                <Typography variant="body2">Ship to: {order.ShipAddress}</Typography>
                <Typography variant="h5" data-testid="order-total">{money(order.Total)}</Typography>
                {order.Status === 'Pending' && (
                  <Button variant="contained" onClick={() => act(api.payOrder, 'Payment received')}
                    data-testid="pay-order">
                    Pay now (simulated)
                  </Button>
                )}
                {(order.Status === 'Pending' || order.Status === 'Paid') && (
                  <Button color="error" variant="outlined" onClick={() => act(api.cancelOrder, 'Order cancelled')}
                    data-testid="cancel-order">
                    Cancel order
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
