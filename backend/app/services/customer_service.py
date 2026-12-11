from app.data.customer_repository import CustomerRepository
from app.models import CurrentUser, Customer, CustomerUpdate
from app.services.errors import BusinessRuleError, ConflictError, NotFoundError


class CustomerService:
    def __init__(self, customers: CustomerRepository):
        self.customers = customers

    def list(self) -> list[Customer]:
        return self.customers.list_all()

    def get(self, cus_id: int) -> Customer:
        customer = self.customers.get(cus_id)
        if customer is None:
            raise NotFoundError(f"Customer {cus_id} not found")
        return customer

    def get_or_create_for_user(self, user: CurrentUser) -> Customer:
        """Find the Customer row for a logged-in Keycloak user.

        1. already linked by Keycloak id -> return it
        2. a row with the same e-mail exists (e.g. seeded data) -> link it
        3. otherwise create a new customer from the token's claims
        """
        customer = self.customers.get_by_keycloak_id(user.sub)
        if customer is not None:
            return customer

        if not user.email:
            raise BusinessRuleError("Access token has no email claim")

        customer = self.customers.get_by_email(user.email)
        if customer is not None:
            if customer.CUS_KeycloakId and customer.CUS_KeycloakId != user.sub:
                raise ConflictError("E-mail is already linked to a different account")
            return self.customers.link_keycloak_id(customer.CUS_Id, user.sub)

        return self.customers.create(
            email=user.email,
            first_name=user.first_name or user.username,
            last_name=user.last_name or "-",
            keycloak_id=user.sub,
        )

    def update_for_user(self, user: CurrentUser, data: CustomerUpdate) -> Customer:
        customer = self.get_or_create_for_user(user)
        return self.customers.update(customer.CUS_Id, data)
