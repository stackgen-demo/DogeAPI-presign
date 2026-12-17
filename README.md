# DogeFlaskAPI

This is an example repository expanding upon [DogeAPI](github.com/appcd-dev/DogeAPI) for a microservice/polyrepo based architecture.

## Functionality

DogeFlaskAPI exposes an API for generating pre-signed URLs for S3 objects within a particular S3 bucket.

## Run the tests

Use a virtual environment outside the repo, then run pytest:

```sh
python -m venv /tmp/doge-venv
/tmp/doge-venv/bin/pip install -r requirements-dev.txt
/tmp/doge-venv/bin/python -m pytest -v tests/test_app.py
```

The tests need no AWS account. They use dummy AWS credentials.
