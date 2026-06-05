"""Network diagnostics API endpoints."""

from fastapi import APIRouter

from app.schemas.checks import (
    DnsCheckRequest,
    DnsCheckResponse,
    EgressCheckRequest,
    EgressCheckResponse,
    HttpCheckRequest,
    HttpCheckResponse,
    TcpCheckRequest,
    TcpCheckResponse,
)
from app.services.network_checks import check_dns, check_egress_urls, check_http, check_tcp

router = APIRouter()


@router.post("/http", response_model=HttpCheckResponse, status_code=200)
async def http_check(payload: HttpCheckRequest) -> HttpCheckResponse:
    """Validate HTTP endpoint availability and response status."""
    return await check_http(payload)


@router.post("/egress", response_model=EgressCheckResponse, status_code=200)
async def egress_check(payload: EgressCheckRequest) -> EgressCheckResponse:
    """Validate outbound namespace access to one or more URLs."""
    return await check_egress_urls(payload)


@router.post("/dns", response_model=DnsCheckResponse, status_code=200)
async def dns_check(payload: DnsCheckRequest) -> DnsCheckResponse:
    """Validate DNS resolution for host records."""
    return await check_dns(payload)


@router.post("/tcp", response_model=TcpCheckResponse, status_code=200)
async def tcp_check(payload: TcpCheckRequest) -> TcpCheckResponse:
    """Validate TCP connectivity to a host and port."""
    return await check_tcp(payload)
