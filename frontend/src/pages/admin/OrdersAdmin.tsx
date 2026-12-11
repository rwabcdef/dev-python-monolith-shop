import {
  FormControl, InputLabel, MenuItem, Paper, Select, Table, TableBody, TableCell, TableContainer, TableHead,
  TableRow, Toolbar, Typography,
} from '@mui/material';
import { useState } from 'react';
import { api } from '../../api/client';
import { ORDER_STATUSES, type Order, type OrderStatus } from '../../api/types';
import { ErrorAlert, Loading, StatusChip, dateTime, money, useLoader } from '../../components/common';
import { useNotify } from '../../components/Notifier';

// Mirrors ALLOWED_TRANSITIONS in backend/app/services/order_service.py.
const NEXT: Record<OrderStatus, OrderStatus[]> = {
  Pending: ['Paid', 'Cancelled'],
  Paid: ['Shipped', 'Cancelled'],
  Shipped: ['Delivered'],
  Delivered: [],
  Cancelled: [],
};

export default function OrdersAdmin() {
  const [filter, setFilter] = useState<OrderStatus | ''>('');
  const { data, error, loading, reload } = useLoader(() => api.allOrders(filter || undefined), [filter]);
  const notify = useNotify();

  const change = async (o: Order, status: OrderStatus) => {
    try {
      await api.setOrderStatus(o.ORD_Id, status);
      notify(`${o.ORD_Number} is now ${status}`, 'success');
      reload();
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  return (
    <Paper>
      <Toolbar sx={{ justifyContent: 'space-between' }}>
        <Typography variant="h6">Orders</Typography>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel id="status-filter">Status</InputLabel>
          <Select labelId="status-filter" label="Status" value={filter}
            onChange={(e) => setFilter(e.target.value as OrderStatus | '')}>
            <MenuItem value="">All</MenuItem>
            {ORDER_STATUSES.map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
          </Select>
        </FormControl>
      </Toolbar>
      <ErrorAlert error={error} />
      {loading ? <Loading /> : (
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Order</TableCell><TableCell>Customer</TableCell><TableCell>Date</TableCell>
                <TableCell align="right">Total</TableCell><TableCell>Status</TableCell><TableCell>Move to</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {data?.map((o) => (
                <TableRow key={o.ORD_Id} hover>
                  <TableCell>{o.ORD_Number}</TableCell>
                  <TableCell>{o.CUS_Email}</TableCell>
                  <TableCell>{dateTime(o.ORD_CreatedAt)}</TableCell>
                  <TableCell align="right">{money(o.ORD_Total)}</TableCell>
                  <TableCell><StatusChip status={o.ORD_Status} /></TableCell>
                  <TableCell>
                    {NEXT[o.ORD_Status].length > 0 && (
                      <Select size="small" value="" displayEmpty onChange={(e) => change(o, e.target.value as OrderStatus)}>
                        <MenuItem value="" disabled>Choose...</MenuItem>
                        {NEXT[o.ORD_Status].map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
                      </Select>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Paper>
  );
}
