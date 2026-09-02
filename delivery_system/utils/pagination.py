from django.core.paginator import Paginator
from rest_framework import status
from rest_framework.response import Response


DEFAULT_PAGE_SIZE = 25
MAX_PAGE_SIZE = 100


def paginate_queryset(request, queryset, default_page_size=DEFAULT_PAGE_SIZE):
    """Paginate a queryset when the caller requests a page.

    The legacy list endpoints can still return their original response shape when
    no pagination query parameter is supplied. Admin screens always send these
    parameters, so large datasets never need to be serialized in one response.
    """
    if 'page' not in request.query_params and 'page_size' not in request.query_params:
        return None

    try:
        page_number = max(int(request.query_params.get('page', 1)), 1)
    except (TypeError, ValueError):
        page_number = 1

    try:
        page_size = int(request.query_params.get('page_size', default_page_size))
    except (TypeError, ValueError):
        page_size = default_page_size
    page_size = min(max(page_size, 1), MAX_PAGE_SIZE)

    paginator = Paginator(queryset, page_size)
    return paginator.get_page(page_number)


def paginated_success_response(data, page_obj):
    """Return the project's standard envelope plus pagination metadata."""
    return Response(
        {
            'message': 'درخواست با موفقیت انجام شد',
            'status': status.HTTP_200_OK,
            'data': data,
            'pagination': {
                'page': page_obj.number,
                'page_size': page_obj.paginator.per_page,
                'total_count': page_obj.paginator.count,
                'total_pages': page_obj.paginator.num_pages,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous(),
            },
        },
        status=status.HTTP_200_OK,
    )
