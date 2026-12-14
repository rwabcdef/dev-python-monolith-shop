import {
  Alert, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import { ErrorAlert, Loading, PageTitle, StatusChip, dateTime, money, useLoader } from '../components/common';

export default function OrdersPage() {
  const { data, error, loading } = useLoader(() => api.myOrders());
  const navigate = useNavigate();

  return (
    <>
      <PageTitle>My orders</PageTitle>
      <ErrorAlert error={error} />
      {loading ? <Loading /> : data?.length === 0 ? (
        <Alert severity="info">You have no orders yet.</Alert>
      ) : (
        <TableContainer component={Paper}>
          <Table data-testid="orders-table">
            <TableHead>
              <TableRow>
                <TableCell>Order</TableCell>
                <TableCell>Date</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Total</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {data?.map((o) => (
                <TableRow key={o.Id} hover sx={{ cursor: 'pointer' }}
                  onClick={() => navigate(`/orders/${o.Id}`)} data-testid="order-row">
                  <TableCell>{o.Number}</TableCell>
                  <TableCell>{dateTime(o.CreatedAt)}</TableCell>
                  <TableCell><StatusChip status={o.Status} /></TableCell>
                  <TableCell align="right">{money(o.Total)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </>
  );
}
