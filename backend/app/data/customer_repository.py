from app.data.db import Db
from app.data.mappers import CustomerMapper
from app.models import Customer, CustomerUpdate

_COLUMNS = (
    '"CUS_Id", "CUS_KeycloakId", "CUS_Email", "CUS_FirstName", "CUS_LastName", '
    '"CUS_Phone", "CUS_Address", "CUS_CreatedAt"'
)


class CustomerRepository:
    def __init__(self, db: Db):
        self.db = db

    def list_all(self) -> list[Customer]:
        return self.db.query(
            CustomerMapper.from_row,
            f'SELECT {_COLUMNS} FROM "Customer" ORDER BY "CUS_LastName", "CUS_FirstName"',
        )

    def get(self, cus_id: int) -> Customer | None:
        return self.db.query_one(
            CustomerMapper.from_row,
            f'SELECT {_COLUMNS} FROM "Customer" WHERE "CUS_Id" = :id',
            id=cus_id,
        )

    def get_by_keycloak_id(self, keycloak_id: str) -> Customer | None:
        return self.db.query_one(
            CustomerMapper.from_row,
            f'SELECT {_COLUMNS} FROM "Customer" WHERE "CUS_KeycloakId" = :kid',
            kid=keycloak_id,
        )

    def get_by_email(self, email: str) -> Customer | None:
        return self.db.query_one(
            CustomerMapper.from_row,
            f'SELECT {_COLUMNS} FROM "Customer" WHERE lower("CUS_Email") = lower(:email)',
            email=email,
        )

    def create(
        self, *, email: str, first_name: str, last_name: str, keycloak_id: str | None
    ) -> Customer:
        return self.db.query_one(
            CustomerMapper.from_row,
            f"""INSERT INTO "Customer" ("CUS_Email", "CUS_FirstName", "CUS_LastName", "CUS_KeycloakId")
                VALUES (:email, :first, :last, :kid)
                RETURNING {_COLUMNS}""",
            email=email,
            first=first_name,
            last=last_name,
            kid=keycloak_id,
        )

    def link_keycloak_id(self, cus_id: int, keycloak_id: str) -> Customer:
        return self.db.query_one(
            CustomerMapper.from_row,
            f"""UPDATE "Customer" SET "CUS_KeycloakId" = :kid WHERE "CUS_Id" = :id
                RETURNING {_COLUMNS}""",
            id=cus_id,
            kid=keycloak_id,
        )

    def update(self, cus_id: int, data: CustomerUpdate) -> Customer | None:
        return self.db.query_one(
            CustomerMapper.from_row,
            f"""UPDATE "Customer" SET "CUS_FirstName" = :CUS_FirstName,
                       "CUS_LastName" = :CUS_LastName, "CUS_Phone" = :CUS_Phone,
                       "CUS_Address" = :CUS_Address
                WHERE "CUS_Id" = :id
                RETURNING {_COLUMNS}""",
            id=cus_id,
            **CustomerMapper.to_params(data),
        )
