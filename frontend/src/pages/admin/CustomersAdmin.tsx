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
                <TableRow key={c.CUS_Id} hover>
                  <TableCell>{c.CUS_Id}</TableCell>
                  <TableCell>{c.CUS_FirstName} {c.CUS_LastName}</TableCell>
                  <TableCell>{c.CUS_Email}</TableCell>
                  <TableCell>{c.CUS_Phone}</TableCell>
                  <TableCell>
                    <Chip size="small" label={c.CUS_KeycloakId ? 'linked' : 'not linked'}
                      color={c.CUS_KeycloakId ? 'success' : 'default'} />
                  </TableCell>
                  <TableCell>{dateTime(c.CUS_CreatedAt)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Paper>
  );
}
