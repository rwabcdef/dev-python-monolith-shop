import {
  Chip, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Toolbar, Typography,
} from '@mui/material';
import { api } from '../../api/client';
import { ErrorAlert, Loading, dateTime, useLoader } from '../../components/common';

export default function CustomersAdmin() {
  const { data, error, loading } = useLoader(() => api.customers());
  return (
    <Paper>
      <Toolbar><Typography variant="h6">Customers</Typography></Toolbar>
      <ErrorAlert error={error} />
      {loading ? <Loading /> : (
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Id</TableCell><TableCell>Name</TableCell><TableCell>E-mail</TableCell>
                <TableCell>Phone</TableCell><TableCell>Keycloak</TableCell><TableCell>Since</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {data?.map((c) => (
                <TableRow key={c.Id} hover>
                  <TableCell>{c.Id}</TableCell>
                  <TableCell>{c.FirstName} {c.LastName}</TableCell>
                  <TableCell>{c.Email}</TableCell>
                  <TableCell>{c.Phone}</TableCell>
                  <TableCell>
                    <Chip size="small" label={c.KeycloakId ? 'linked' : 'not linked'}
                      color={c.KeycloakId ? 'success' : 'default'} />
                  </TableCell>
                  <TableCell>{dateTime(c.CreatedAt)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Paper>
  );
}
