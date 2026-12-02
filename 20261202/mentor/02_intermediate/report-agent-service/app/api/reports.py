"""D33 보고서 REST API. Agent Tool은 읽기 전용 그대로 유지한다."""
from typing import Annotated
from fastapi import APIRouter, Request, Path, Query
from app.schemas.agent import Category
from app.services.errors import ServiceError
from app.schemas.reports import (ReportDraft,ReportUpdate,ReportList,ReportDetail,ReportSummary,
    IndexRequest,Deleted,SchemaCheck)

def guard_origin(request: Request):
    # Same-Origin Browser에서만 쓰기 요청을 허용한다. 인증을 대체하지 않는다.
    origin=request.headers.get('origin')
    if origin is not None and origin != f'{request.url.scheme}://{request.url.netloc}':
        raise ServiceError('WRITE_SCOPE_DENIED','origin_mismatch')

router=APIRouter(prefix='/api/v1/reports',tags=['reports'])
Rid=Annotated[int,Path(ge=1,le=9007199254740991)]  # Browser 안전 정수 범위


def service(request):
    # CRUD는 health()를 호출하지 않는다. GPU/LLM을 불필요하게 요구하지 않는다.
    return request.app.state.get_runtime().reports


@router.get('/schema-check',response_model=SchemaCheck)
def schema(request:Request):
    return service(request).check_schema()


@router.get('/summary',response_model=ReportSummary)
def summary(request:Request):
    return service(request).summary()


@router.get('',response_model=ReportList)
def list_reports(request:Request,category_code:Category|None=None,
                 keyword:Annotated[str|None,Query(max_length=100)]=None,
                 page:Annotated[int,Query(ge=1,le=100000)]=1,
                 page_size:Annotated[int,Query(ge=1,le=100)]=20):
    return service(request).list(category_code,keyword.strip() or None if keyword else None,page,page_size)


@router.get('/{report_id}',response_model=ReportDetail)
def get_report(report_id:Rid,request:Request):
    return service(request).get(report_id)


@router.post('',response_model=ReportDetail,status_code=201)
def create_report(body:ReportDraft,request:Request):
    guard_origin(request)
    return service(request).create(body)


@router.put('/{report_id}',response_model=ReportDetail)
def update_report(report_id:Rid,body:ReportUpdate,request:Request):
    guard_origin(request)
    return service(request).update(report_id,body)


@router.delete('/{report_id}',response_model=Deleted)
def delete_report(report_id:Rid,request:Request,
                  revision:Annotated[int,Query(ge=1,le=2147483647)]):
    guard_origin(request)
    return service(request).delete(report_id,revision)


@router.get('/{report_id}/index-status',response_model=ReportDetail)
def index_status(report_id:Rid,request:Request):
    return service(request).get(report_id)


@router.post('/{report_id}/index',response_model=ReportDetail)
def index_report(report_id:Rid,body:IndexRequest,request:Request):
    guard_origin(request)
    return service(request).index(report_id,body.revision)
