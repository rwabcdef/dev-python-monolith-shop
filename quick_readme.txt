
#--------------------------------------------------------------------
## Tests

cd tests
# all tests
.\.venv\Scripts\python -m pytest

# run api tests
.\.venv\Scripts\python -m pytest api

# run all product service unit tests
# ..\backend\.venv\Scripts\python -m pytest ..\backend\tests\unit\test_product_service.py -v
#--------------------------------------------------------------------
