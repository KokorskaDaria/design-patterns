from fastapi import HTTPException, Request


def get_service(request: Request):
    service = request.app.state.service
    if service is None:
        raise HTTPException(status_code=503, detail="Model is unavailable")
    return service
