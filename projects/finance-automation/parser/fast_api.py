from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from email_parser import parse_bac, parse_proamerica
from pydantic import BaseModel, field_validator
from typing import List
from fastapi.responses import JSONResponse
import logging
import os
import sys

logger = logging.getLogger("fastapi")

API_KEY = os.environ["PARSER_API_KEY"]
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(key: str = Security(api_key_header)) -> str:
    if key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return key

class EmailItem(BaseModel):
    html: str
    from_address: str

    @field_validator("html")
    def html_must_not_be_empty(cls, html_content):

        if not html_content.strip():
            raise ValueError("html cannot be empty")

        return html_content

    @field_validator("from_address")
    def address_must_not_be_empty(cls, email):

        if not email.strip():
            raise ValueError("from_address cannot be empty")
            
        return email

from_addreses = {
    "notificacion@notificacionesbaccr.com": parse_bac,
    "info@promerica.fi.cr": parse_proamerica,
} 

app = FastAPI()

@app.get("/",  status_code=200)
def health():
    return {"message": "Server is up"}

@app.post("/parser",  status_code=201)
def parse_html(items: List[EmailItem], _key: str = Depends(verify_api_key)):

    if not items:
        return JSONResponse(status_code=400, content={"message": "No items provided"})

    logger.info(f"Received {len(items)} items")
    
    transactions = []
    try:
        for item in items:
            html = item.html
            parser_fn = from_addreses.get(item.from_address)

            if not parser_fn:
                raise ValueError(f"No mapped parser for sender: {item}")
            transactions.append(parser_fn(html))

    except Exception:
        logger.exception("Error encountered while parsing items")
        return JSONResponse(status_code=422, content={"message": "Unable to parse provided items"})

    if len(transactions) == 0:
        return JSONResponse(status_code=400, content={"message": "No items parsed"})

    return {"message": transactions}
