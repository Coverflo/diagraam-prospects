from fastapi import Depends, HTTPException, params
from utils.mistral import MistralNotConfiguredError, caller_credentials


def require_caller() -> None:
    try:
        credentials = caller_credentials()
    except MistralNotConfiguredError as error:
        raise HTTPException(status_code=401, detail="Authentication required") from error
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required")


segment = "v1"
dependencies: tuple[params.Depends, ...] = (Depends(require_caller),)
